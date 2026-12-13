"""A measured workload, two scoring policies and a narrow discovery contract."""

import json
import threading
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from http.client import HTTPConnection

import pytest

from bounty.protocol import ROOT, canonical
from subnet import api, discovery, market, tasks, transport
from subnet.infra import analysis

BASE = ROOT / "evidence" / "infra"


def test_counts_from_raw_observations_and_output_hashes():
    doc = analysis.recorded()
    summary = analysis.summarize(doc)
    assert summary == json.loads((BASE / "report.json").read_bytes())
    assert (
        summary["paired_requests"],
        summary["identical_token_streams"],
        summary["prefixes_containing_eos"],
    ) == (64, 64, 0)
    assert (
        summary["primary"]["deadline_us"]
        == 8403088
        == 4 * summary["calibration_median_us"]
    )
    for section, expected in [
        (summary["primary"], (64, 32, 0, 31, 65, 8)),
        (summary["sensitivity"]["3x"], (64, 24, 0, 21, 67, 8)),
        (summary["sensitivity"]["5x"], (64, 40, 0, 38, 66, 8)),
        (summary["all_complete"], (64, 64, 64, 64, 0, 0)),
    ]:
        a, b = section["schedules"]["round_robin"], section["schedules"]["serial"]
        assert (
            a["started"],
            b["started"],
            a["completed"],
            b["completed"],
            section["differences"],
            section["reversed_releases"],
        ) == expected
        assert section["reversal"] == (expected[-1] > 0)
    rows = api.infra_rows()
    assert rows == json.loads((BASE / "rows.json").read_bytes()) and len(rows) == 128
    for j in range(64):
        pair = [r for r in rows if r["request"] == j]
        assert len(pair) == 2 and pair[0]["token_sha256"] == pair[1]["token_sha256"]


@pytest.mark.parametrize(
    "change",
    [
        "one_missing",
        "order",
        "tokens",
        "length",
        "clock",
        "calibration",
        "deadline",
        "model",
        "source",
        "relabel",
    ],
)
def test_reject_mismatched_or_retimed_workload(change):
    trace = deepcopy(analysis.recorded())
    entry = trace["runs"][1]["rows"][0]
    if change == "one_missing":
        trace["runs"][0]["rows"].pop()
    if change == "order":
        trace["runs"].reverse()
    if change == "tokens":
        entry["token_sha256"] = "f" * 64
    if change == "length":
        entry["tokens"] = 31
    if change == "clock":
        entry["first_us"] = entry["end_us"] + 1
    if change == "calibration":
        trace["calibration"].pop()
    if change == "deadline":
        trace["deadline_us"] += 1
    if change == "model":
        trace["model"] = "another model"
    if change == "source":
        trace["protocol_sha256"] = "f" * 64
    if change == "relabel":
        entry["request"] = 2
    with pytest.raises(ValueError):
        analysis.summarize(trace)


def test_deadline_is_inclusive_and_requires_the_full_prefix():
    r = {"tokens": 32, "end_us": 1200, "deadline_us": 1200}
    assert tasks.reference(tasks.INFRA, r)
    assert not tasks.reference(tasks.INFRA, dict(r, end_us=1201))
    assert not tasks.reference(tasks.INFRA, dict(r, tokens=31))


def test_fresh_infra_miners_share_one_bounty_and_revoke():
    issuer = transport.fresh_key()
    with transport.pool(issuer.ss58_address) as peers:
        doc = market.run_market(issuer, peers, tasks.INFRA)
    result = market.verify_market(doc)
    assert result["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
    assert result["winners"] == {tasks.EARLY: ["1", "2"]}
    assert [r["status"] for r in result["claims"]] == [
        "shared",
        "shared",
        "duplicate",
        "rejected",
        "duplicate",
        "rejected",
    ]
    assert [v["changes"] for v in result["versions"].values()] == [65, 0]
    assert sum(t["amount"] for t in result["ledger"]) == 10000
    revocation = market.revoke(
        issuer, doc, "A revised delivery requirement needs a new audit"
    )
    assert not market.certificate_active(doc, revocation)


def test_routing_needs_matching_scope_and_evidence():
    offered = discovery.catalog()
    queries = discovery.examples()
    for name, task in api.CASES.items():
        need = queries[name]
        matches = discovery.match(need, offered)
        assert matches["status"] == "audited_scope_only"
        assert [m["task"] for m in matches["matches"]] == [task]
        assert not discovery.match(replace(need, version="v1"), offered)["matches"]
        require_field = discovery.match(need, offered, field_evidence=True)
        assert (
            not require_field["matches"]
            and require_field["status"] == "field_trial_needed"
        )
    for name in ("coding", "robotics", "research"):
        assert discovery.match(queries[name], offered)["status"] == "no_matching_audit"
    schedule = queries["infra"]
    for changed in [
        replace(schedule, prefix_tokens=64),
        replace(schedule, deadline_us=3000000),
    ]:
        assert not discovery.match(changed, offered)["matches"]
    frozen = [dict(o, active_at_snapshot=False) for o in offered]
    assert not discovery.match(schedule, frozen)["matches"]


def test_summary_is_rebuilt_from_verified_evidence():
    built = api.snapshot()
    assert canonical(built) == canonical(json.loads(api.STATIC.read_bytes()))
    for key, c in built["cases"].items():
        assert (
            c["receipt_sha256"]
            == sha256((ROOT / c["receipt"]).read_bytes()).hexdigest()
        )
        assert c["signed_exchanges"] == 8 and c["offer"]["active_at_snapshot"]
        assert c["chain"]["real_tokens"] is False and c["simulation"] is True
        assert (
            c["paid_points"] + c["refund_points"] + c["balance_points"]
            == c["budget_points"]
        )
        assert sum(entry["points"] for entry in c["claims"]) == 70
        assert sum(node["points"] for node in c["nodes"]) == 100
        assert c["chain"]["validator_emission_share"] == pytest.approx(0.5, abs=0.0001)
        assert c["versions"]["v2"]["changes"] == 0
        assert (
            c["chain"]["weights_block"]
            < c["chain"]["commitment_block"]
            < c["chain"]["yuma_block"]
            <= c["chain"]["finalized_block"]
        )
        assert c["root_count"] == (2 if key == "retrieval" else 1)


def test_read_only_loopback_endpoints_do_not_mutate_the_market():
    with api.server(0) as server:
        assert server.server_address[0] == "127.0.0.1"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:

            def get(route, method="GET"):
                conn = HTTPConnection(*server.server_address, timeout=6)
                try:
                    conn.request(method, route)
                    res = conn.getresponse()
                    return res.status, res.read()
                finally:
                    conn.close()

            code, raw = get("/v1/summary")
            assert code == 200 and json.loads(raw)["schema"] == api.SCHEMA
            assert len(json.loads(get("/v1/infra/rows")[1])) == 128
            assert json.loads(get("/v1/cases/infra")[1])["chain"]["yuma_block"] == 4243
            assert json.loads(get("/v1/discover/infra?field=1")[1])["matches"] == []
            assert json.loads(get("/v1/discover/math")[1])["matches"][0]["rows"] == 5709
            assert get("/v1/unknown")[0] == 404
            assert get("/v1/summary", "POST")[0] == 501
            assert get("/v1/summary")[1] == raw
        finally:
            server.shutdown()
            thread.join(timeout=3)
