"""End-to-end invariants for real evidence, including negative and no-winner paths."""

import copy
import csv
import io
import json

import pytest

from bounty.audit.verify_receipt import check
from bounty.ledger.service import Store
from bounty.math500 import vsr
from bounty.math500.vsr_data import covered
from bounty.math500.worked_examples import check_examples
from bounty.orders.competition import compete, proposals
from bounty.orders.vsr_trial import execute
from bounty.protocol import ROOT, active, digest
from experiment.evaluate import judge
from experiment.sample import last_box
from experiment.selection import METHODS, compare, propose, signals

EVIDENCE = ROOT / "evidence/vsr"


def test_scope_and_coverage():
    spec = vsr.contract()
    rows = vsr.inspect(spec, "v1")
    result = vsr.summary(spec)
    assert result["total"] == 8000 == len(rows) + 2128 + 163
    assert result["problems"] == 367 and len(result["affected"]) == 9
    assert result["original"] == 4412 and result["corrected"] == 4496
    assert result["false_negative"] == 84 and result["false_positive"] == 0
    assert result["by_form"] == dict(
        latex_style=50, decimal_fraction=23, unreduced_fraction=11
    )
    assert vsr.cross_check(vsr.scope(spec)) == {
        k: r["expected"] for k, r in rows.items()
    }
    assert all(not r["mismatch"] for r in vsr.inspect(spec, "v2").values())
    assert all(
        not rows[f"M266.{i:02d}"]["accepted"] and rows[f"M266.{i:02d}"]["expected"]
        for i in range(16)
    )
    assert rows[vsr.FEATURED]["line"] == 4257 and not rows[vsr.NEGATIVE]["expected"]
    assert len(list(csv.DictReader(io.StringIO(vsr.differences_csv(spec))))) == 84
    assert sum(v["rows"] for v in check_examples().values()) == 84


@pytest.mark.parametrize(
    "txt",
    [
        "1/0",
        r"\frac{1}{0}",
        "-",
        "1.4%",
        "x",
        "1e-4",
        None,
        ["1"],
        "2" * 13,
        ".25",
        r"\sqrt{3}",
    ],
)
def test_scope_excludes_unsupported(txt):
    assert not covered(txt)


def test_extraction_and_signs():
    a = last_box(r"\boxed{0} then \boxed{-\frac{9}{100}}")
    assert last_box(r"\boxed{1}\boxed{2") is None
    assert a == r"-\frac{9}{100}"
    assert judge(a, "-0.09")["exact"] and not judge(a, "0.09")["exact"]
    assert judge(a, "-0.09")["symbolic"]
    assert signals(dict(answer=r"\frac{22}{66}", reference=r"\frac{1}{3}")) == (
        False,
        False,
        True,
    )
    assert signals(dict(answer=r"\frac{1}{4}", reference=r"\dfrac{1}{4}")) == (
        True,
        False,
        False,
    )
    assert signals(dict(answer="0.25", reference=r"\frac{1}{4}")) == (
        False,
        True,
        False,
    )


def test_selection_is_blind_to_verdict():
    pool = [
        dict(id=r["id"], answer=r["answer"], reference=r["reference"])
        for r in vsr.archive()["rows"]
    ]
    for method in METHODS[:-1]:
        picks = propose(pool, method, 77, 24)
        assert len(set(picks)) == 24 and picks == propose(
            vsr.archive()["rows"], method, 77, 24
        )
    assert proposals("random", "round_robin", 0)[0][0] == 1
    assert proposals("random", "round_robin", 1)[0][0] == 2
    with pytest.raises(ValueError):
        propose(pool, "exact_scan", 0, 1)


def test_comparison_reports_cap_and_cost():
    rows = [
        dict(id="a", problem_id=0, answer="1/2", reference="0.5", exact=True),
        dict(id="b", problem_id=0, answer="2/4", reference="0.5", exact=True),
    ]
    r = compare(rows, seeds=4)
    assert r["by_budget"]["6"]["submitted"] == 2 and r["candidates"] == 2
    assert r["by_budget"]["6"]["means"]["round_robin"] == dict(
        rows=2, questions=1, forms=1, root_found=1
    )
    assert r["rows_screened_after_pool"]["exact_scan"] == 2


def test_full_signed_order(tmp_path):
    db = Store(tmp_path / "orders.db")
    order = execute(db)
    assert [c["status"] for c in order["versions"]["v1"]["claims"]] == [
        "first",
        "duplicate",
        "rejected",
    ]
    res = check(order)
    assert res["signed_submissions"] == 7 and res["payments"] == dict(
        Nova=70, Iris=15, Orion=15
    )
    assert res["refund"] == res["balance"] == 0
    revoked = db.update(
        order["id"], order["revision"], "revoke", reason="review independence lost"
    )
    assert active(revoked)["certificate"]["revoked"]["reason"]
    assert len(revoked["ledger"]) == 5


def test_manual_race_and_all_rejected(tmp_path):
    db = Store(tmp_path / "orders.db")
    assert check(compete(db))["payments"] == dict(Atlas=70, Iris=15, Orion=15)
    result = check(execute(db, submissions=[(1, vsr.NEGATIVE)]))
    assert result["refund"] == 70 and result["payments"] == dict(Iris=15, Orion=15)
    assert check(execute(db, submissions=[]))["refund"] == 70


def test_audit_rules(tmp_path):
    db = Store(tmp_path / "orders.db")
    order = db.create("scope", 100, "v1", vsr.DATASET)
    oid = order["id"]
    for i in range(3):
        db.update(oid, i, "challenge", uid=1, case=vsr.FEATURED)
    with pytest.raises(ValueError):
        db.update(oid, 3, "challenge", uid=1, case=vsr.NEGATIVE)
    db.update(oid, 3, "verify")
    with pytest.raises(ValueError):
        db.update(oid, 4, "audit", uid=1)
    with pytest.raises(ValueError):
        db.update(oid, 4, "audit", uid=3, labels={})
    db.update(oid, 4, "audit", uid=3)
    with pytest.raises(ValueError):
        db.update(oid, 5, "audit", uid=3)
    with pytest.raises(ValueError):
        db.update(oid, 5, "settle")
    with pytest.raises(ValueError):
        db.update(oid, 5, "close")
    assert db.read(oid)["ledger"] == []


def test_shipped_evidence():
    for name, n in (("receipt", 7), ("race", 10)):
        assert (
            check(json.loads((EVIDENCE / f"{name}.json").read_bytes()))[
                "signed_submissions"
            ]
            == n
        )


def test_receipt_rejects_bad_decisions_transfers_and_proofs():
    case = json.loads((EVIDENCE / "receipt.json").read_bytes())
    for change in (
        "points",
        "signature",
        "row",
        "scope",
        "labels",
        "weights",
        "snapshot",
        "event",
        "actor",
        "audit",
    ):
        data = copy.deepcopy(case)
        first = data["versions"]["v1"]
        if change == "points":
            data["ledger"][0]["amount"] -= 1
        if change == "signature":
            first["claims"][0]["proof"]["headers"]["X-Bittensor-Signature"] = (
                "0x" + "00" * 64
            )
        if change == "row":
            first["rows"][vsr.FEATURED]["line"] = 0
        if change == "scope":
            data["spec"]["model"] = "unspecified"
        if change == "labels":
            first["audits"][0]["labels"][vsr.FEATURED] = False
        if change == "weights":
            data["proposed_weights"]["1"] = 0.85
        if change == "snapshot":
            data["snapshot_sha256"] = "1" * 64
        if change == "event":
            data["events"][3]["action"] = "settle"
        if change == "actor":
            data["actors"]["1"] = "Unknown"
        if change == "audit":
            first["audits"][1]["method"] = "submitted"
        if change != "snapshot":
            data["snapshot_sha256"] = digest(
                {
                    k: v
                    for k, v in data.items()
                    if k
                    not in (
                        "actors",
                        "snapshot_sha256",
                        "simulated",
                        "units",
                        "balance",
                        "proposed_weights",
                    )
                }
            )
        with pytest.raises(ValueError):
            check(data)
