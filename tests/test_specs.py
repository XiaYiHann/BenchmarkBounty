"""Unit, negative-security, discovery, and 4-process E2E tests for AuditSpec SDK."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from bounty.protocol import ROOT, canonical, digest
from subnet import discovery, market, specs, tasks, transport
from subnet.proof import verify_bundle

TOOL_SPEC_PATH = ROOT / "examples" / "specs" / "tool_call_json_audit.json"
SLA_SPEC_PATH = ROOT / "examples" / "specs" / "custom_sla_audit.json"


def _base_spec_payload() -> dict:
    return {
        "schema": specs.SCHEMA,
        "id": "mini-json-check",
        "title": "Mini JSON Equivalence Fixture",
        "version": "1.0.0",
        "capability": {"domain": "testing", "test": "mini-json"},
        "oracle": "json equal ignoring key order and whitespace",
        "source": "synthetic unit test fixture",
        "synthetic": True,
        "methods": ["canonical_a", "structural_b"],
        "strategies": ["strat_a", "strat_b"],
        "roots": ["json/format"],
        "rule": {
            "type": "json_equiv",
            "actual": "output",
            "expected": "reference",
            "ignore_key_order": True,
            "ignore_whitespace": True,
            "numeric_int_float_equiv": True,
            "numeric_tolerance": 0.0,
        },
        "root_rules": [
            {
                "root": "json/format",
                "when": {
                    "type": "json_equiv",
                    "actual": "output",
                    "expected": "reference",
                },
            }
        ],
        "signals": {
            "strat_a": {
                "type": "string_diff_metric",
                "filter_archived": False,
                "left": "output",
                "right": "reference",
                "metric": "whitespace_delta",
            },
            "strat_b": {
                "type": "boolean_rule",
                "filter_archived": False,
                "rule": {
                    "type": "json_hint",
                    "actual": "output",
                    "expected": "reference",
                    "kind": "reordered_tokens",
                },
            },
        },
        "records": [
            {
                "id": "C1",
                "archived": True,
                "input": {"output": '{"a":1,"b":2}', "reference": '{"a":1,"b":2}'},
            },
            {
                "id": "C2",
                "archived": False,
                "input": {"output": '{"b": 2, "a": 1}', "reference": '{"a":1,"b":2}'},
            },
            {
                "id": "C3",
                "archived": False,
                "input": {"output": '{"a":1,"b":3}', "reference": '{"a":1,"b":2}'},
            },
        ],
    }


def test_specs_module_contains_no_dynamic_code_execution():
    src = (ROOT / "subnet" / "specs.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    forbidden = {"eval", "exec", "compile", "__import__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in forbidden, f"Forbidden call: {node.func.id}"


def test_shipped_example_specs_validate_and_cross_agree():
    tc = specs.load_spec(TOOL_SPEC_PATH)
    assert len(tc.records()) == 60
    assert tc.roots == (
        "json/key-order",
        "json/whitespace",
        "json/numeric-equivalence",
    )
    a = tc.truth(tc.methods[0])
    b = tc.truth(tc.methods[1])
    ref = "".join("1" if tc.reference(r) else "0" for r in tc.records())
    assert a == b == ref
    diffs = [r for r in tc.records() if r["archived"] != tc.reference(r)]
    assert len(diffs) == 18
    counts = {root: 0 for root in tc.roots}
    for row in diffs:
        counts[tc.root_cause(row)] += 1
    assert counts == {
        "json/key-order": 6,
        "json/whitespace": 6,
        "json/numeric-equivalence": 6,
    }
    for strat in tc.strategies:
        assert tc.investigate(strat, 0, "v2") == []

    sla = specs.load_spec(SLA_SPEC_PATH)
    assert len(sla.records()) == 32
    assert sla.truth(sla.methods[0]) == sla.truth(sla.methods[1])
    assert sla.truth(sla.methods[0]) == "".join(
        "1" if sla.reference(r) else "0" for r in sla.records()
    )
    sla_diffs = [r for r in sla.records() if r["archived"] != sla.reference(r)]
    assert len(sla_diffs) == 14
    for strat in sla.strategies:
        assert sla.investigate(strat, 0, "v2") == []

    # Built-in task surface must remain unchanged.
    assert tasks.TASKS == (tasks.MATH, tasks.RETRIEVAL, tasks.INFRA)
    assert len(discovery.examples()) == 6


@pytest.mark.parametrize(
    "case",
    [
        {"a": '{"x":true}', "b": '{"x":1}', "expect": False},
        {"a": '{"x":false}', "b": '{"x":0}', "expect": False},
        {"a": '{"x":1}', "b": '{"x":1.0}', "expect": True},
        {"a": '{"x":1e2}', "b": '{"x":100}', "expect": True},
        {"a": '{"x":-0.0}', "b": '{"x":0}', "expect": True},
        {"a": '{"x":1,"x":2}', "b": '{"x":2}', "expect": False},
        {"a": '{"x":1}', "b": '{"x":1.0000005}', "tol": 1e-6, "expect": True},
        {"a": '{"x":1}', "b": '{"x":1.00001}', "tol": 1e-6, "expect": False},
        {
            "a": '```json\n{"b":2,"a":1}\n```',
            "b": '{"a":1,"b":2}',
            "fence": True,
            "expect": True,
        },
        {
            "a": '{"a":1,"ts":"old"}',
            "b": '{"a":1,"ts":"new"}',
            "ignore": ["ts"],
            "expect": True,
        },
        {
            "a": '{"a":1,"b":2}',
            "b": '{"b":2,"a":1}',
            "order": False,
            "expect": False,
        },
        {
            "a": '{"a": 1, "b": 2}',
            "b": '{"b":2,"a":1}',
            "ws": False,
            "expect": False,
        },
        {
            "a": '{"a":1,"b":2}',
            "b": '{"a":1.0,"b":2}',
            "int_float": False,
            "expect": False,
        },
        {
            "a": '{"a": 1, "b": {"c": 2}}',
            "b": '{"b": {"c": 2}, "a": 1}',
            "ws": False,
            "expect": True,
        },
    ],
)
def test_rule_engines_agree_on_json_edge_cases(case):
    rule = {
        "type": "json_equiv",
        "actual": "a",
        "expected": "b",
        "ignore_key_order": case.get("order", True),
        "ignore_whitespace": case.get("ws", True),
        "numeric_int_float_equiv": case.get("int_float", True),
        "numeric_tolerance": case.get("tol", 0.0),
        "strip_code_fences": case.get("fence", False),
        "ignore_fields": case.get("ignore", []),
    }
    inp = {"a": case["a"], "b": case["b"]}
    for engine in ("canonical", "structural", "reference"):
        assert specs.eval_rule(rule, inp, engine=engine) is case["expect"], engine


def test_additional_declarative_rule_types():
    row = {
        "ranking": ["A", "A", "B"],
        "relevant": ["A", "B"],
        "tag": "  Alpha  ",
        "a": 10,
        "b": 4,
        "c": 12,
    }
    assert specs.eval_rule(
        {"type": "set_overlap", "actual": "ranking", "expected": "relevant", "top_k": 2, "min_hits": 2, "distinct": True},
        row,
    ) is False
    assert specs.eval_rule(
        {"type": "set_overlap", "actual": "ranking", "expected": "relevant", "top_k": 2, "min_hits": 2, "distinct": False},
        row,
    ) is True
    assert specs.eval_rule(
        {"type": "field_eq", "left": "tag", "value": "alpha", "strip_whitespace": True, "case_insensitive": True},
        row,
    ) is True
    assert specs.eval_rule(
        {"type": "threshold_cmp", "left": {"sub": ["a", "b"]}, "op": "<=", "right": {"min": ["c", {"const": 6}]}},
        row,
    ) is True
    assert specs.eval_rule(
        {"type": "any", "rules": [
            {"type": "string_rule", "actual": "tag", "op": "contains", "value": "zzz"},
            {"type": "string_rule", "actual": "tag", "op": "contains", "value": "Alpha"},
        ]},
        row,
    ) is True
    assert specs.eval_rule(
        {"type": "threshold_cmp", "left": "flag", "op": "==", "right": {"const": 1}},
        {"flag": True},
    ) is False


def test_verifier_edge_case_regressions():
    # 1. Exact arithmetic in threshold_cmp across all 3 engines (0.1 + 0.2 <= 0.3).
    thr = {
        "type": "threshold_cmp",
        "left": {"add": [{"const": 0.1}, {"const": 0.2}]},
        "op": "<=",
        "right": {"const": 0.3},
    }
    for engine in ("canonical", "structural", "reference"):
        assert specs.eval_rule(thr, {}, engine=engine) is True, engine

    # 2. Exact tolerance boundary in json_equiv across 3 independent engines (1.0 vs 1.3, tol=0.3).
    tol_rule = {
        "type": "json_equiv",
        "actual": "a",
        "expected": "b",
        "numeric_tolerance": 0.3,
    }
    tol_inp = {"a": '{"v": 1.0}', "b": '{"v": 1.3}'}
    for engine in ("canonical", "structural", "reference"):
        assert specs.eval_rule(tol_rule, tol_inp, engine=engine) is True, engine

    # Also verify canonical engine uses flattened leaf path, not _json_structural_eq.
    from unittest.mock import patch

    with patch.object(specs, "_json_structural_eq", side_effect=AssertionError("shared comparator")):
        assert specs.eval_rule(tol_rule, tol_inp, engine="canonical") is True

    # 3. numeric_int_float_equiv=False strictly rejects int vs float even within tolerance.
    strict_type_rule = {
        "type": "json_equiv",
        "actual": "a",
        "expected": "b",
        "numeric_int_float_equiv": False,
        "numeric_tolerance": 1e-3,
    }
    for engine in ("canonical", "structural", "reference"):
        assert specs.eval_rule(strict_type_rule, {"a": '{"v": 1}', "b": '{"v": 1.0}'}, engine=engine) is False
        assert specs.eval_rule(strict_type_rule, {"a": '{"v": 1}', "b": '{"v": 1.0001}'}, engine=engine) is False
        assert specs.eval_rule(strict_type_rule, {"a": '{"v": 1.0}', "b": '{"v": 1.0001}'}, engine=engine) is True

    # 4. Signed zero (-0.0 vs 0.0) agrees across all 3 engines when numeric_int_float_equiv=False.
    signed_zero_rule = {
        "type": "json_equiv",
        "actual": "a",
        "expected": "b",
        "numeric_int_float_equiv": False,
        "numeric_tolerance": 0.0,
    }
    for engine in ("canonical", "structural", "reference"):
        assert specs.eval_rule(signed_zero_rule, {"a": '{"v": -0.0}', "b": '{"v": 0.0}'}, engine=engine) is True

    # 5. ignore_whitespace=False catches whitespace BEFORE punctuation tokens.
    ws_rule = {
        "type": "json_equiv",
        "actual": "a",
        "expected": "b",
        "ignore_key_order": True,
        "ignore_whitespace": False,
    }
    for engine in ("canonical", "structural", "reference"):
        assert specs.eval_rule(ws_rule, {"a": '{"a" :1 ,"b":2 }', "b": '{"a":1,"b":2}'}, engine=engine) is False
        assert specs.eval_rule(ws_rule, {"a": ' {"a":1}', "b": '{"a":1}'}, engine=engine) is False
        assert specs.eval_rule(ws_rule, {"a": '{"a":1} ', "b": '{"a":1}'}, engine=engine) is False

    # 6. diversity_buckets uses independent per-bucket cursors.
    rows = [
        {"id": "R1", "archived": False, "input": {"tag": "b12"}},
        {"id": "R3", "archived": False, "input": {"tag": "b2"}},
        {"id": "R2", "archived": False, "input": {"tag": "b3"}},
        {"id": "R0", "archived": False, "input": {"tag": "none"}},
    ]
    sig = {
        "type": "diversity_buckets",
        "buckets": [
            {"type": "string_rule", "actual": "tag", "op": "equals", "value": "b12"},
            {"type": "string_rule", "actual": "tag", "op": "contains", "value": "2"},
            {"type": "string_rule", "actual": "tag", "op": "equals", "value": "b3"},
        ],
    }
    assert specs._select_candidates(rows, sig, 3) == ["R1", "R3", "R2"]

    # 7. set_overlap keeps bool disjoint from int (True != 1, False != 0).
    for distinct in (True, False):
        assert specs.eval_rule(
            {"type": "set_overlap", "actual": "a", "expected": "b", "min_hits": 1, "distinct": distinct},
            {"a": [True, False], "b": [1, 0]},
        ) is False
        assert specs.eval_rule(
            {"type": "set_overlap", "actual": "a", "expected": "b", "min_hits": 1, "distinct": distinct},
            {"a": [True], "b": [True]},
        ) is True
    assert specs.eval_rule(
        {"type": "set_overlap", "actual": "a", "expected": "b", "exact_match": True},
        {"a": [True], "b": [1]},
    ) is False
    # Unhashable element in actual returns False instead of raising TypeError.
    for distinct in (True, False):
        assert specs.eval_rule(
            {"type": "set_overlap", "actual": "a", "expected": "b", "min_hits": 1, "distinct": distinct},
            {"a": [{"x": 1}], "b": ["ok"]},
        ) is False
    assert specs.eval_rule(
        {"type": "set_overlap", "actual": "a", "expected": "b", "exact_match": True},
        {"a": [{"x": 1}], "b": ["ok"]},
    ) is False


@pytest.mark.parametrize(
    "mutator, match",
    [
        (lambda d: d.pop("oracle"), "missing required fields"),
        (lambda d: d.pop("spec_digest"), "missing required fields"),
        (lambda d: d.__setitem__("extra_key", 1), "unknown fields"),
        (lambda d: d.__setitem__("spec_digest", "0" * 64), "digest mismatch"),
        (
            lambda d: d["records"][0].__setitem__("archived", False),
            "digest mismatch",
        ),
        (
            lambda d: d.__setitem__("rule", {"type": "python_eval", "code": "1+1"}),
            "Unknown rule type",
        ),
        (
            lambda d: d["signals"]["strat_a"].__setitem__("type", "exec_signal"),
            "Unknown signal type",
        ),
        (
            lambda d: d["root_rules"][0].__setitem__("root", "unpriced/root"),
            "not declared in roots",
        ),
        (
            lambda d: d["records"].append(deepcopy(d["records"][0])),
            "Duplicate record id",
        ),
        (
            lambda d: d.__setitem__(
                "root_rules",
                [
                    {
                        "root": "json/format",
                        "when": {"type": "string_rule", "actual": "output", "op": "equals", "value": "never"},
                    }
                ],
            ),
            "No root_rule matched",
        ),
        (
            lambda d: d.__setitem__(
                "rule",
                {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": {"type": "not", "rule": d["rule"]}}}}}}}}},
            ),
            "maximum rule depth",
        ),
    ],
)
def test_invalid_specs_rejected(mutator, match):
    raw = specs.seal_spec(_base_spec_payload())
    needs_reseal = "digest mismatch" not in match and "missing required fields" not in match and "unknown fields" not in match
    mutator(raw)
    if needs_reseal:
        raw["spec_digest"] = specs.compute_spec_digest(raw)
    with pytest.raises(ValueError, match=match):
        specs.validate_spec(raw)


def test_load_spec_rejects_nan_duplicate_keys_and_oversize(tmp_path):
    bad_nan = tmp_path / "nan.json"
    bad_nan.write_text('{"x": NaN}', encoding="utf-8")
    with pytest.raises(ValueError, match="Non-standard JSON"):
        specs.load_spec(bad_nan)

    dup = tmp_path / "dup.json"
    dup.write_text('{"a": 1, "a": 2}', encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate JSON object key"):
        specs.load_spec(dup)

    payload = _base_spec_payload()
    payload["records"] = [
        {"id": f"R{i}", "archived": True, "input": {"output": '{"a":"' + ("x" * 300) + '"}', "reference": '{"a":"' + ("x" * 300) + '"}'}}
        for i in range(300)
    ]
    payload["spec_digest"] = specs.compute_spec_digest(payload)
    big = tmp_path / "big.json"
    big.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="exceeds"):
        specs.load_spec(big)


def test_end_to_end_signed_4_process_tool_call_and_sla_specs():
    tc = specs.load_spec(TOOL_SPEC_PATH)
    sla = specs.load_spec(SLA_SPEC_PATH)
    key = transport.fresh_key()
    with transport.pool(key.ss58_address) as peers:
        # 1. Tool-call canonical JSON showcase (60 rows, 3 roots, 4 claim statuses)
        doc_tc = market.run_market(key, peers, tc.task_id, seed=0)
        res_tc = market.verify_market(doc_tc)
        assert res_tc["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
        assert res_tc["refund"] == 0 and res_tc["balance"] == 0
        assert set(res_tc["winners"]) == set(tc.roots)
        statuses = {c["status"] for c in res_tc["claims"]}
        assert statuses == {"first", "shared", "duplicate", "rejected"}
        v1, v2 = res_tc["versions"].values()
        assert (v1["changes"], v2["changes"]) == (18, 0)
        assert v1["covered"] == 60 and v2["covered"] == 60
        assert res_tc["certificate"] is not None

        # Contract tamper & strip checks
        stripped = deepcopy(doc_tc["contract"])
        del stripped["audit_spec"]
        with pytest.raises(ValueError, match="embedded audit_spec"):
            tasks.check_contract(stripped)
        tampered = deepcopy(doc_tc)
        tampered["contract"]["audit_spec"]["records"][0]["archived"] = False
        with pytest.raises(ValueError):
            market.verify_market(tampered)
        builtin_with_spec = deepcopy(doc_tc["contract"])
        builtin_with_spec["benchmark"]["task"] = tasks.RETRIEVAL
        with pytest.raises(ValueError, match="Task ID does not match"):
            tasks.check_contract(builtin_with_spec)

        # 2. Custom SLA deadline showcase (32 rows, 2 roots)
        doc_sla = market.run_market(key, peers, sla.task_id, seed=0)
        res_sla = market.verify_market(doc_sla)
        assert res_sla["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
        assert res_sla["refund"] == 0
        assert set(res_sla["winners"]) == set(sla.roots)
        s1, s2 = res_sla["versions"].values()
        assert (s1["changes"], s2["changes"]) == (14, 0)
        assert res_sla["certificate"] is not None


def test_buggy_v2_rule_withholds_certificate_in_signed_round():
    payload = _base_spec_payload()
    payload["v2_rule"] = {
        "type": "string_rule",
        "actual": "output",
        "op": "equals",
        "expected": "reference",
    }
    sealed = specs.seal_spec(payload)
    adapter = specs.validate_spec(sealed)
    tasks.register_spec(adapter)
    key = transport.fresh_key()
    with transport.pool(key.ss58_address) as peers:
        doc = market.run_market(key, peers, adapter.task_id, seed=0)
    res = market.verify_market(doc)
    assert res["certificate"] is None
    assert res["withheld"]["reasons"] == ["json/format"]


def test_cli_spec_run_and_fresh_verify_and_discovery(tmp_path):
    receipt = tmp_path / "tc_round.json"
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "subnet",
            "--spec",
            str(TOOL_SPEC_PATH),
            "--seed",
            "0",
            "--out",
            str(receipt),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=90,
        check=True,
    )
    info = json.loads(run.stdout)
    assert info["spec_id"] == "tool-call-json-audit"
    assert info["verified_exchanges"] == 8
    assert info["changes"] == [18, 0]
    assert info["simulated_points"] == {"1": 35.0, "2": 35.0, "3": 15.0, "4": 15.0}
    assert info["certificate_status"] == "issued_at_snapshot"
    assert info["scope"] == "signed HTTP market only"
    assert info["real_tokens"] is False
    assert receipt.stat().st_size < 1024 * 1024

    # Fresh process replay without --spec
    verify = subprocess.run(
        [sys.executable, "-m", "subnet", "--verify", str(receipt)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    replayed = json.loads(verify.stdout)
    assert replayed == info
    bundle = json.loads(receipt.read_bytes())
    assert verify_bundle(bundle)["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}

    # Conflicting flags rejected
    bad_combo = subprocess.run(
        [sys.executable, "-m", "subnet", "--spec", str(TOOL_SPEC_PATH), "--task", tasks.MATH],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert bad_combo.returncode != 0
    bad_verify = subprocess.run(
        [sys.executable, "-m", "subnet", "--verify", str(receipt), "--spec", str(TOOL_SPEC_PATH)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert bad_verify.returncode != 0

    # Discovery CLI & API integration
    disc = subprocess.run(
        [sys.executable, "-m", "subnet.discovery", "--spec", str(TOOL_SPEC_PATH)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    disc_data = json.loads(disc.stdout)
    assert disc_data["scope"] == "spec_only"
    assert disc_data["spec_id"] == "tool-call-json-audit"
    assert disc_data["need"] == {
        "domain": "tool-calling",
        "test": "canonical-json-equivalence",
        "version": "v2",
        "prefix_tokens": None,
        "deadline_us": None,
    }
    assert disc_data["status"] == "no_matching_audit"
    sla_disc = discovery.inspect_spec(SLA_SPEC_PATH)
    assert sla_disc["need"]["prefix_tokens"] == 32
    assert sla_disc["need"]["deadline_us"] == 1000
    # capability() also works directly on a declarative spec contract
    assert discovery.capability(bundle["market"]["contract"]["benchmark"]["task"], bundle["market"]["contract"]) == discovery.Need(
        "tool-calling", "canonical-json-equivalence"
    )
    assert canonical(bundle["market"]["contract"]["audit_spec"]) == canonical(
        json.loads(TOOL_SPEC_PATH.read_bytes())
    )
