"""Network, settlement, certificate and development-chain acceptance tests."""

import json
import os
from copy import deepcopy
from pathlib import Path

import bittensor as bt
import pytest

from bounty.protocol import canonical, digest
from subnet import localchain, market, tasks, transport
from subnet.proof import FORMAT, anchor, check_observation, verify_bundle

SAMPLES = Path(__file__).resolve().parents[1] / "evidence" / "subnet"


@pytest.fixture(scope="module")
def peers():
    key = transport.fresh_key()
    with transport.pool(key.ss58_address) as members:
        yield key, members


@pytest.fixture(scope="module")
def fixture_round(peers):
    key, members = peers
    return market.run_market(key, members, tasks.RETRIEVAL)


def test_dual_root_budget_and_sealed_phases(peers, fixture_round):
    key, members = peers
    assert len({p["pid"] for p in members.values()} | {os.getpid()}) == 5
    assert len({p["port"] for p in members.values()}) == 4
    assert len({p["hotkey"] for p in members.values()} | {key.ss58_address}) == 5
    doc = fixture_round
    assert doc["contract"]["policies"] == {"3": "cross", "4": "symbolic"}
    result = market.verify_market(doc)
    assert result["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
    assert result["winners"] == {tasks.DUP: ["1"], tasks.DEPTH: ["2"]}
    assert result["balance"] == result["refund"] == 0
    assert sum(row["amount"] for row in result["ledger"]) == doc["contract"]["budget"]
    assert [row["status"] for row in result["claims"]].count("duplicate") == 3
    assert [row["status"] for row in result["claims"]].count("rejected") == 1
    v1, v2 = result["versions"].values()
    assert (v1["changes"], v2["changes"]) == (4, 0)
    assert v1["release_sha256"] != v2["release_sha256"]
    assert v1["agreement_sha256"] == v2["agreement_sha256"] == v2["release_sha256"]
    assert len(doc["transcript"]) == 8
    for i, t in enumerate(doc["transcript"]):
        assert t["response"]["body"]["request_hash"] == digest(t["request"])
        if i < 2:
            assert set(t["response"]["body"]["result"]) == {"commitment"}
        if i >= 6:
            repair = t["request"]["body"]["seal"]
            assert repair == result["repair"] and repair["closed_review"] == digest(v1)
            assert repair["prior"][t["uid"]] == digest(
                doc["transcript"][i - 2]["response"]["body"]["result"]
            )


def test_real_archive_end_to_end(peers):
    key, members = peers
    doc = market.run_market(key, members, tasks.MATH)
    r = market.verify_market(doc)
    first, second = r["versions"].values()
    assert (
        first["covered"],
        first["original_positive"],
        first["reviewed_positive"],
    ) == (5709, 4412, 4496)
    assert (
        first["changes"] == 84 and len({key[:4] for key in first["changed_cases"]}) == 9
    )
    assert len([key for key in first["changed_cases"] if key.startswith("M266.")]) == 16
    assert first["unresolved"] and not second["unresolved"]
    assert 84 <= first["recomputed"] <= 84 + 6 + 64 and second["recomputed"] == 64
    assert first["sample_seed"] != second["sample_seed"]
    assert (first["changes"], second["changes"]) == (84, 0)
    assert r["paid"] == {"1": 7000, "3": 1500, "4": 1500}
    assert r["proposed_weights"] == {"1": 0.7, "3": 0.15, "4": 0.15}
    assert r["certificate"]["evidence"]["version"] == "v2"


def outages(monkeypatch, members, slots):
    previous = transport.post
    missing = {members[u]["port"] for u in slots}

    def post(port, *args):
        if port in missing:
            raise TimeoutError("Unavailable during the test round")
        return previous(port, *args)

    monkeypatch.setattr(transport, "post", post)


@pytest.mark.parametrize("slots", [("1",), ("1", "2")])
def test_unavailable_challengers_keep_refunds_out_of_weights(peers, monkeypatch, slots):
    key, members = peers
    outages(monkeypatch, members, slots)
    res = market.verify_market(market.run_market(key, members, tasks.RETRIEVAL))
    assert set(res["faults"]) == set(slots)
    assert not set(slots) & set(res["paid"])
    assert res["balance"] == 0 and sum(res["paid"].values()) + res["refund"] == 10000
    assert "publisher" not in res["proposed_weights"]
    assert sum(res["proposed_weights"].values()) == pytest.approx(1)
    if len(slots) == 2:
        assert res["refund"] == 7000
        assert res["proposed_weights"] == {"3": 0.5, "4": 0.5}


@pytest.mark.parametrize("missing", ["3", "4"])
def test_missing_reviewer_freezes_without_settlement(peers, monkeypatch, missing):
    key, members = peers
    outages(monkeypatch, members, [missing])
    monkeypatch.setattr(
        market,
        "allocation",
        lambda *args: pytest.fail("Settlement on a disputed order"),
    )
    with pytest.raises(market.FrozenRound, match="Missing review"):
        market.run_market(key, members, tasks.RETRIEVAL)


def test_tie_splits_one_priced_root_and_refunds_the_rest(fixture_round):
    r = fixture_round
    opening = r["transcript"][2]["response"]["body"]["result"]["reports"][0]
    res = market.allocation(
        r["contract"],
        tasks.RETRIEVAL,
        r["result"]["versions"],
        {"1": [opening, opening], "2": [opening, opening]},
    )
    assert res["paid"] == {"1": 1750, "2": 1750, "3": 1500, "4": 1500}
    assert res["refund"] == 3500
    assert [e["status"] for e in res["claims"]] == [
        "shared",
        "shared",
        "duplicate",
        "duplicate",
    ]
    assert sum(x["amount"] for x in res["ledger"]) == 10000


def test_self_audit_and_extra_reward_rule_rejected(fixture_round):
    c = deepcopy(fixture_round["contract"])
    c["registry"]["1"] = c["registry"]["4"]
    with pytest.raises(ValueError, match="Four different"):
        tasks.check_contract(c)
    c = deepcopy(fixture_round["contract"])
    c["audit_per_version_per_uid"] = 801
    with pytest.raises(ValueError, match="Contract mismatch"):
        tasks.check_contract(c)
    with pytest.raises(ValueError, match="Validator cannot"):
        market.validate_round(fixture_round["contract"], c["registry"]["2"], [], {})


@pytest.mark.parametrize(
    "change", ["edition", "partial", "disputed", "both_wrong", "map"]
)
def test_incomplete_or_wrong_review_freezes(fixture_round, change):
    review = {
        e["uid"]: deepcopy(e["response"]["body"]["result"])
        for e in fixture_round["transcript"][4:6]
    }
    initial = tasks.bits(tasks.published(tasks.RETRIEVAL, "v1"))

    def flip(entry):
        bits = entry["labels"]
        entry["labels"] = str(1 - int(bits[0])) + bits[1:]
        entry["changes"] = [i for i, c in enumerate(entry["labels"]) if c != initial[i]]

    if change == "edition":
        review["3"]["edition"] = "v2"
    if change == "partial":
        review["4"]["labels"] = ""
    if change == "map":
        review["4"]["changes"] = []
    if change in ("disputed", "both_wrong"):
        flip(review["4"])
    if change == "both_wrong":
        flip(review["3"])
    with pytest.raises(market.FrozenRound):
        market.check_reviews(tasks.RETRIEVAL, "v1", review, set(), "test", 8)


@pytest.mark.parametrize(
    "field",
    ["draw", "report", "order", "ledger", "seal", "exchange", "paid", "signature"],
)
def test_signed_receipt_detects_changes(fixture_round, field):
    doc = deepcopy(fixture_round)
    log = doc["transcript"]
    if field == "draw":
        doc["draw_openings"]["v2"] = "0" * 64
    if field == "report":
        log[3]["response"]["body"]["result"]["reports"][0]["case"] = "invented"
    if field == "order":
        doc["contract"]["order"] = "1" * 32
    if field == "ledger":
        doc["result"]["ledger"][0]["amount"] += 1
    if field == "seal":
        log[6]["request"]["body"]["seal"] = None
    if field == "exchange":
        log[6]["response"] = log[4]["response"]
    if field == "paid":
        doc["result"]["paid"]["2"] = 10000
    if field == "signature":
        doc["attestation"]["signature"] = "00" * 64
    with pytest.raises((ValueError, bt.http_auth.AuthError)):
        market.verify_market(doc)


def test_revoke_preserves_paid_history(peers, fixture_round):
    key, _ = peers
    doc = deepcopy(fixture_round)
    assert market.certificate_active(doc)
    cancellation = market.revoke(key, doc, "New evidence outside the sample")
    assert not market.certificate_active(doc, cancellation)
    assert doc == fixture_round
    with pytest.raises(ValueError):
        market.revoke(transport.fresh_key(), doc, "New question")
    with pytest.raises(ValueError):
        market.revoke(key, doc, " ")
    cancellation["data"]["certificate"] = "0" * 64
    with pytest.raises(ValueError):
        market.certificate_active(doc, cancellation)


def test_live_and_archived_signature_rules():
    key = transport.fresh_key()
    other = transport.fresh_key().ss58_address
    packet = transport.envelope(key, other, "/audit", {"scope": "x"})
    store = bt.http_auth.InMemoryNonceStore()

    def read():
        return transport.receive(packet, "/audit", key.ss58_address, other, store)

    assert read() == {"scope": "x"}
    with pytest.raises(bt.http_auth.AuthError):
        read()
    packet["headers"] = bt.http_auth.sign(
        key,
        method="POST",
        path="/audit",
        receiver_ss58=other,
        body=canonical(packet["body"]),
        nonce_ns=1,
    )
    with pytest.raises(bt.http_auth.AuthError):
        read()
    assert (
        transport.receive(
            packet, "/audit", key.ss58_address, other, store, archived=True
        )
        == packet["body"]
    )


@pytest.mark.parametrize("value", ["ws://example.org", None, 0, 65536, True])
def test_non_local_port_causes_no_rpc(value):
    with pytest.raises(ValueError):
        localchain.check_endpoint(value)


def test_wrong_genesis_rejected(monkeypatch):
    responses = {
        "system_chainType": "Local",
        "system_chain": "Bittensor",
        "chain_getBlockHash": "0x" + "0" * 64,
    }
    monkeypatch.setattr(
        localchain, "request", lambda port, method, params: responses[method]
    )
    with pytest.raises(ValueError, match="genesis"):
        localchain.check_endpoint(19644)


@pytest.mark.parametrize(
    "weights",
    [{1: 7000, 2: 3000}, {1: 7000, 3: 1500, 4: 1000}, {1: 65536, 3: 14000, 4: 14000}],
)
def test_invalid_chain_readback_rejected(weights):
    with pytest.raises(ValueError):
        localchain.verify_weights({1: 0.7, 3: 0.15, 4: 0.15}, weights)


def test_shipped_localnet_receipt():
    b = json.loads((SAMPLES / "localnet.json").read_bytes())
    assert b["format"] == FORMAT
    r = verify_bundle(b)
    assert (
        b["chain"]["binding"]["network"] == "local"
        and b["chain"]["real_tokens"] is False
    )
    assert r["paid"] == {"1": 7000, "3": 1500, "4": 1500}
    assert b["chain"]["commitment_blake2b"] == anchor(b["market"])
    assert b["chain"]["normalized"] == pytest.approx(r["proposed_weights"], abs=0.0001)
    b["chain"]["raw_u16"]["1"] -= 1
    with pytest.raises(ValueError):
        verify_bundle(b)
    with pytest.raises(ValueError):
        check_observation(b["market"], b["chain"])
    b["chain"] = None
    with pytest.raises(ValueError):
        verify_bundle(b)


def test_signed_market_and_archived_live_readback_match():
    from subnet.proof import check_epoch

    b = json.loads((SAMPLES / "localnet.json").read_bytes())
    r = json.loads((SAMPLES / "readback.json").read_bytes())
    saved = b["chain"]
    assert (
        r["historical_states_checked"] == 2
        and r["netuid"] == saved["binding"]["netuid"]
    )
    assert r["finalized"] >= saved["read_at"]
    assert (
        len(
            {tx["block_hash"] for tx in saved["transactions"]}
            | {saved["read_hash"], saved["initial"]["read_hash"]}
        )
        == r["historical_hashes_checked"]
    )
    for field in ("raw_u16", "commitment", "identity", "uids", "hotkeys"):
        assert saved[field] == r["current_observation"][field]
    check_observation(b["market"], r["current_observation"])
    captured = check_epoch(b["market"], saved)
    assert check_epoch(b["market"], r["current_observation"]) == captured
    assert captured["validator_fraction_of_total_emission"] == pytest.approx(
        0.5, abs=0.0001
    )
    assert captured["miner_incentive"] == pytest.approx(
        {"1": 0.7, "3": 0.15, "4": 0.15}, abs=0.0001
    )
    assert captured["miner_emission_split"] == pytest.approx(
        captured["miner_incentive"], abs=0.0001
    )


@pytest.mark.parametrize(
    "fault",
    [
        "zero",
        "wrong_incentive",
        "wrong_emission",
        "permit",
        "inactive",
        "prior",
        "registrations",
    ],
)
def test_gate_needs_real_epoch_outputs_and_registered_peers(fault):
    from subnet.proof import block_id, check_epoch, check_timeline

    b = json.loads((SAMPLES / "localnet.json").read_bytes())
    doc = b["market"]
    proof = b["chain"]
    s = proof["state"]
    if fault == "zero":
        s["Incentive"] = [0] * 5
    if fault == "wrong_incentive":
        s["Incentive"][2] = 1
    if fault == "wrong_emission":
        s["Emission"][3] //= 2
    if fault == "permit":
        s["ValidatorPermit"][0] = False
    if fault == "inactive":
        s["Active"][0] = False
    if fault == "prior":
        s["LastYumaStepBlock"] = s["LastUpdate"][0]
    if fault == "registrations":
        s["LastUpdate"][1] += 1
    # Exercise the observation logic itself, independently of signature checks.
    with pytest.raises(ValueError):
        check_timeline(doc, proof, [block_id(x) for x in proof["transactions"]])
        check_epoch(doc, proof)


def test_shipped_http_only_retrieval_receipt_cannot_inherit_another_chain():
    b = json.loads((SAMPLES / "retrieval.json").read_bytes())
    assert b["chain"] is None and b["market"]["contract"]["benchmark"]["synthetic"]
    assert verify_bundle(b)["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
    b["chain"] = json.loads((SAMPLES / "localnet.json").read_bytes())["chain"]
    with pytest.raises(ValueError, match="Wrong binding"):
        verify_bundle(b)


def test_published_runs_cross_check_without_an_rpc(monkeypatch):
    from subnet.audit import audit_examples

    monkeypatch.setattr(bt, "Client", lambda *a, **kw: pytest.fail("Unexpected RPC"))
    rows = audit_examples()
    assert [x["netuid"] for x in rows] == [6, 2, 3, None, 4]
    assert [x["roots"] for x in rows] == [1, 1, 2, 2, 1]
    assert len({r["certificate"] for r in rows}) == 5


@pytest.mark.parametrize(
    "wrong", ["network", "state", "address", "call", "slot", "epoch"]
)
def test_bad_archival_readback(wrong):
    from subnet.audit import validate_reader

    b = json.loads((SAMPLES / "archive" / "math.json").read_bytes())
    r = json.loads((SAMPLES / "archive" / "math.reads.json").read_bytes())["client_a"]
    if wrong == "network":
        r["netuid"] += 1
    if wrong == "state":
        r["historical_states_checked"] = 0
    if wrong == "address":
        r["decoded_extrinsics"][-1]["signer"] = "unknown"
    if wrong == "call":
        r["decoded_extrinsics"][-2]["function"] = "set_commitment"
    if wrong == "slot":
        r["decoded_extrinsics"][2]["extrinsic_id"] = "1-0000"
    if wrong == "epoch":
        r["current_epoch"]["miner_incentive"]["2"] = 1
    with pytest.raises(ValueError):
        validate_reader(b, r, decoded=True)


def test_decoded_weights_bound_to_signer_mechanism_and_amounts():
    from types import SimpleNamespace

    from subnet.calls import check_call

    b = json.loads((SAMPLES / "archive" / "math.json").read_bytes())
    c = b["chain"]
    tx = c["transactions"][-2]
    h, i = map(int, tx["extrinsic_id"].split("-"))
    block = SimpleNamespace(
        hash=tx["block_hash"], number=h, extrinsics=[None] * (i + 1)
    )
    params = {
        "netuid": c["binding"]["netuid"],
        "dests": [1, 3, 4],
        "weights": [65535, 14043, 14043],
        "mecid": 0,
        "version_key": 0,
    }
    e = {
        "address": b["market"]["validator"],
        "extrinsic_hash": "0x" + "1" * 64,
        "call": {
            "call_module": "SubtensorModule",
            "call_function": "set_mechanism_weights",
            "call_args": [{"name": k, "value": v} for k, v in params.items()],
        },
    }
    block.extrinsics[i] = e
    assert check_call(b, tx, block, "owner")["signer"] == b["market"]["validator"]
    e["address"] = "other"
    with pytest.raises(ValueError):
        check_call(b, tx, block, "owner")
    e["address"] = b["market"]["validator"]
    params["weights"][0] -= 1
    with pytest.raises(ValueError):
        check_call(b, tx, block, "owner")


def test_api_adversarial_and_specs_routes_and_cli(monkeypatch):
    import http.client
    import subprocess
    import sys
    import threading

    from subnet import api

    # specs_catalog() exposes bundled declarative fixtures with required metadata
    catalog = api.specs_catalog()
    assert catalog["schema"] == "benchmark-bounty/specs/v1"
    by_id = {s["spec_id"]: s for s in catalog["specs"]}
    assert {"tool-call-json-audit", "custom-sla-audit"} <= set(by_id)
    for item in catalog["specs"]:
        assert {
            "spec_id",
            "spec_digest",
            "title",
            "record_count",
            "root_causes",
            "filename",
        } <= set(item)
        assert len(item["spec_digest"]) == 64
    assert by_id["tool-call-json-audit"]["record_count"] == 60
    assert by_id["custom-sla-audit"]["record_count"] == 32

    # Ensure endpoints(snapshot()) does NOT eagerly execute adversarial suite
    monkeypatch.setattr(api, "_ADVERSARIAL_BYTES", None)
    endpoints = api.endpoints(api.snapshot())
    assert api._ADVERSARIAL_BYTES is None
    assert "/v1/summary" in endpoints
    assert "/v1/adversarial" not in endpoints

    # Serve /v1/specs and lazy-cached /v1/adversarial on an ephemeral loopback port
    with api.server(0) as http_srv:
        thread = threading.Thread(target=http_srv.serve_forever, daemon=True)
        thread.start()
        try:
            def get(path):
                conn = http.client.HTTPConnection(
                    "127.0.0.1", http_srv.server_port, timeout=30
                )
                try:
                    conn.request("GET", path)
                    resp = conn.getresponse()
                    return resp.status, resp.read()
                finally:
                    conn.close()

            code, raw_specs = get("/v1/specs")
            assert code == 200
            assert json.loads(raw_specs) == catalog

            assert api._ADVERSARIAL_BYTES is None
            code, raw_adv1 = get("/v1/adversarial")
            assert code == 200
            adv1 = json.loads(raw_adv1)
            assert adv1["schema"] == "benchmark-bounty/adversarial/v1"
            assert adv1["deterministic"] is True
            assert adv1["real_tokens"] is False
            assert adv1["commit_reveal_integrity"]["attacks_blocked"] == 8

            code, raw_adv2 = get("/v1/adversarial")
            assert code == 200 and raw_adv2 == raw_adv1
            assert api.adversarial_summary()["report_sha256"] == adv1["report_sha256"]
        finally:
            http_srv.shutdown()

    # CLI flags --specs and --adversarial
    res_specs = subprocess.run(
        [sys.executable, "-m", "subnet.api", "--specs"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(res_specs.stdout) == catalog

    res_adv = subprocess.run(
        [sys.executable, "-m", "subnet.api", "--adversarial"],
        capture_output=True,
        text=True,
        check=True,
    )
    cli_adv = json.loads(res_adv.stdout)
    assert cli_adv["report_sha256"] == adv1["report_sha256"]
