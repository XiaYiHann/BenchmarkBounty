"""Redelivery, underwriting, withdrawals, scarcity and the published worker row."""

import json
from copy import deepcopy

import pytest

from bounty.protocol import ROOT, canonical, digest
from subnet import api, discovery, economy, exchange, market, tasks, transport
from subnet.audit import load
from subnet.proof import verify_bundle
from subnet.tasks import INFRA, MATH, RETRIEVAL

ARCHIVE = ROOT / "evidence" / "economy"
ORDERS = ROOT / "evidence" / "settlement"


@pytest.fixture(scope="module")
def workers():
    key = transport.fresh_key()
    with transport.pool(key.ss58_address) as members:
        yield key, members


@pytest.fixture(scope="module")
def fresh(workers):
    key, peers = workers
    return exchange.build_window(key, peers)


def recalculate(doc):
    return exchange.settle_window(
        doc["contract"],
        doc["publication"],
        doc["commission"],
        doc["launch"],
        doc["requests"],
        doc["reviews"],
        doc["withdrawals"],
    )


def test_single_version_withheld_and_revoked_are_distinct():
    v1, v2 = (load(ORDERS, v + ".json") for v in ("v1", "v2"))
    first, second = map(verify_bundle, (v1, v2))
    assert first["withheld"]["reasons"] == [tasks.EARLY]
    assert first["certificate"] is None
    assert first["refund"] == 1500 and sum(first["paid"].values()) == 8500
    assert not market.certificate_active(v1["market"])
    with pytest.raises(ValueError, match="No eligible"):
        discovery.inspect_offer(v1)
    assert second["refund"] == 8500 and second["paid"] == {"3": 750, "4": 750}
    assert not second["claims"] and second["proposed_weights"] == {"3": 0.5, "4": 0.5}
    notice = load(ORDERS, "revoked.json")
    assert discovery.inspect_offer(v2)["active_at_snapshot"]
    assert not discovery.inspect_offer(v2, notice)["active_at_snapshot"]
    assert exchange.sale_offer(INFRA, v2, notice)["active_at_snapshot"] is False
    assert digest(second["ledger"]) == second["certificate"]["evidence"]["ledger"]
    assert verify_bundle(v2) == second
    with pytest.raises(ValueError):
        market.certificate_active(v1["market"], notice)
    notice["data"]["reason"] += "?"
    with pytest.raises(ValueError):
        market.certificate_active(v2["market"], notice)


@pytest.mark.parametrize("amount", [10, 130, 10000])
def test_custom_budget_refunds_exactly_and_immutable(workers, amount):
    key, peers = workers
    doc = market.run_market(
        key, peers, INFRA, single_version="v2", budget_points=amount
    )
    verified = market.verify_market(doc)
    assert verified["refund"] == 85 * amount
    assert sum(verified["paid"].values()) == 15 * amount
    assert len(doc["transcript"]) == 6 and verified["repair"] is None
    assert all(t["version"] == "v2" for t in doc["transcript"])
    doc["contract"]["budget"] += 1000
    with pytest.raises(ValueError):
        market.verify_market(doc)


@pytest.mark.parametrize("amount", [None, 0, -10, 5, 11, 10010, True, 100.0, "10"])
def test_nonconforming_escrow_rejected(amount):
    assert not tasks.valid_budget(amount)


def test_repaired_challengers_do_not_consult_validator_truth(monkeypatch):
    def unexpected(*args):
        pytest.fail("A challenge miner used the validator's reference.")

    monkeypatch.setattr(tasks, "reference", unexpected)
    for t in tasks.TASKS:
        for strategy in tasks.STRATEGIES[t]:
            assert tasks.investigate(t, strategy, 0, "v2") == []
    labels = list(tasks.published(INFRA, "v2"))
    affected = {r["case"] for r in tasks.investigate(INFRA, "long_tail", 0)}
    for i, r in enumerate(tasks.records(INFRA)):
        if r["id"] in affected:
            labels[i] = not labels[i]
    monkeypatch.setattr(tasks, "published", lambda *_: labels)
    reports = tasks.investigate(INFRA, "long_tail", 0, "v2")
    assert len(reports) > 0 and {r["case"] for r in reports} == affected


def test_window_conserves_both_ledgers_and_weights_once(fresh):
    r = exchange.verify_window(fresh)
    u = r["usage"]
    assert (
        u["replays"] == 1
        and len(u["sales"]) == len({s["run_id"] for s in u["sales"]}) == 11
    )
    assert u["demand"] == {INFRA: 5, MATH: 5, RETRIEVAL: 1}
    assert (sum(u["balances"].values()), u["revenue"], u["creator_income"]) == (
        4000,
        11000,
        8800,
    )
    assert all(not x["delivery"]["new_inference"] for x in u["sales"])
    assert u["sales"][0]["delivery"]["scores"]["serial"] == {"passed": 31, "issued": 64}
    assert u["sales"][5]["delivery"]["scores"]["all"] == {
        "passed": 4496,
        "issued": 5709,
    }
    assert r["reserves"] == {INFRA: 1000, MATH: 850, RETRIEVAL: 200}
    assert len(r["review_orders"]) == 1 and r["pending"] == []
    review = r["review_orders"][0]
    assert review["previous"] != review["renewed"]
    assert (review["task"], review["funded"], review["paid"], review["returned"]) == (
        MATH,
        1000,
        150,
        850,
    )
    assert review["previous"] == r["offers"][MATH]["certificate"]
    assert review["renewed"] == fresh["reviews"][0]["result"]["certificate"]["id"]
    assert not exchange.priorities(r["offers"], u, r["priority"][0]["funding"])
    assert r["paid"] == {"1": 3500, "2": 3500, "3": 1575, "4": 1575}
    assert r["proposed_weights"]["1"] == pytest.approx(35 / 101.5)
    assert r["proposed_weights"]["3"] == pytest.approx(15.75 / 101.5)
    assert (
        sum(r["paid"].values())
        + sum(u["balances"].values())
        + u["creator_income"]
        + sum(r["reserves"].values())
        == 25000
    )
    assert r["field_utility"] is None


def test_catalog_binding_is_part_of_the_signed_publisher_scope(
    fresh, monkeypatch, tmp_path
):
    changed = tmp_path / "altered.json"
    prior = load(ARCHIVE.parent / "subnet", "localnet.json")
    prior["market"]["result"]["certificate"]["id"] = "0" * 64
    changed.write_text(json.dumps(prior))
    monkeypatch.setitem(discovery.SOURCES, MATH, changed)
    with pytest.raises(ValueError, match="Imported certificate snapshot"):
        exchange.verify_window(fresh)


def test_if_audit_never_sells_no_usage_reward_accrues(fresh):
    doc = dict(fresh, requests=[], reviews=[])
    result = recalculate(doc)
    assert result["usage"]["revenue"] == 0
    assert not result["priority"] and not result["review_orders"]
    assert result["paid"] == fresh["launch"]["result"]["paid"]
    assert all(v == 0 for v in result["reserves"].values())


def test_withdraw_before_sales_drops_only_the_affected_product(workers):
    key, peers = workers
    doc = exchange.build_window(key, peers, demand=(5, 6, 5), withdraw_launch=True)
    result = exchange.verify_window(doc)
    assert result["usage"]["demand"] == {INFRA: 0, MATH: 6, RETRIEVAL: 5}
    assert (
        result["priority"][0]["task"] == MATH
        and result["pending"][0]["task"] == RETRIEVAL
    )
    assert result["reserves"][INFRA] == 0
    assert not market.certificate_active(doc["launch"], doc["withdrawals"][INFRA])
    assert result["paid"]["1"] == doc["launch"]["result"]["paid"]["1"]


def test_signed_buyer_order_for_withdrawn_asset_is_rejected(workers, fresh):
    key, _ = workers
    notice = market.revoke(key, fresh["launch"], "End of pilot")
    with pytest.raises(ValueError, match="Withdrawn certificate"):
        recalculate(dict(fresh, withdrawals={INFRA: notice}))
    with pytest.raises(ValueError, match="revocation link"):
        market.certificate_active(fresh["reviews"][0], notice)
    with pytest.raises(ValueError):
        recalculate(dict(fresh, withdrawals={MATH: notice}))


def test_review_capacity_respects_risk_and_unspent_usage(fresh):
    offers = fresh["result"]["offers"]
    events = [
        dict(task=t, buyer=j, renewal=200, run_id=f"{t}-{j}")
        for t in exchange.ORDER
        for j in range(5)
    ]
    ranked = exchange.priorities(offers, {"sales": events})
    assert [x["task"] for x in ranked] == [RETRIEVAL, MATH]
    assert exchange.priorities(offers, {"sales": events}, ranked[0]["funding"]) == [
        ranked[1]
    ]
    assert not exchange.priorities(
        offers, {"sales": [e for e in events if e["buyer"] < 4]}
    )
    assert not exchange.priorities(
        offers, {"sales": [{**e, "buyer": 1} for e in events]}
    )
    assert not exchange.priorities(
        offers, {"sales": [{**e, "renewal": 199} for e in events]}
    )


def test_buyer_and_sponsor_are_bound_to_version_price_and_window(fresh):
    spec = fresh["contract"]
    stock = fresh["result"]["offers"]
    sample = fresh["requests"][0]
    with pytest.raises(ValueError, match="Incorrect scope"):
        exchange.meter({**spec, "window": "e" * 32}, stock, [sample])
    for k, val in [
        ("price", 0),
        ("asset_id", "x"),
        ("certificate", "x"),
        ("buyer", spec["publisher"]),
    ]:
        other = deepcopy(sample)
        other["data"][k] = val
        with pytest.raises(ValueError):
            exchange.meter(spec, stock, [other])
    for addr in [
        spec["publisher"],
        spec["validator"],
        spec["sponsor"],
        spec["registry"]["1"],
    ]:
        with pytest.raises(ValueError, match="overlap"):
            exchange.policy(
                spec["window"],
                spec["validator"],
                spec["registry"],
                spec["publisher"],
                spec["sponsor"],
                [addr],
            )
    with pytest.raises(ValueError):
        recalculate(dict(fresh, commission=fresh["publication"]))


def test_reissue_or_missing_review_and_fake_contribution_rejected(fresh, workers):
    for reviews in [[], fresh["reviews"] * 2, [fresh["launch"]]]:
        with pytest.raises(ValueError):
            recalculate(dict(fresh, reviews=reviews))
    doc = deepcopy(fresh)
    doc["result"]["paid"]["1"] += 100
    with pytest.raises(ValueError, match="signature mismatch"):
        exchange.verify_window(doc)
    doc.pop("attestation")
    doc["attestation"] = market.sign_statement(
        workers[0], {"window": doc["contract"]["window"], "digest": digest(doc)}
    )
    with pytest.raises(ValueError, match="differs from the signed work"):
        exchange.verify_window(doc)


def test_shipped_ledger_two_reader_logs_and_api():
    view = economy.economic_summary()
    assert canonical(view) == canonical(json.loads(economy.STATIC.read_bytes()))
    assert canonical(view) == api.endpoints(api.snapshot())["/v1/economy"]
    batch = view["window"]
    assert batch["signed_exchanges"] == 14
    assert batch["chain"]["readers"] == [9481, 9603]
    assert batch["chain"]["decoded_calls_per_read"] == 12
    assert batch["opening_total"] == sum(batch["closing"].values()) == 250
    assert batch["portfolio"][INFRA]["review_state"] == "new_this_window"
    assert batch["portfolio"][MATH]["review_state"] == "reviewed"
    assert batch["portfolio"][RETRIEVAL]["review_state"] == "below_threshold"
    assert batch["captured_epoch"]["miner_emission_split"] == pytest.approx(
        batch["weights"], abs=0.0001
    )
    assert view["field_utility"] is None and not view["real_tokens"]
    assert view["offline_controls"]["empty"]["jobs"] == []
    assert view["offline_controls"]["withdraw"]["waitlist"] == [RETRIEVAL]
    one, two = [load(ARCHIVE, n) for n in ("readback.json", "second-read.json")]
    bundle = load(ARCHIVE, "window.json")
    with pytest.raises(ValueError, match="distinct"):
        economy.chain_summary(bundle, one, one)
    two["decoded_extrinsics"][1]["hash"] = "0x" + "e" * 64
    with pytest.raises(ValueError, match="Decoded calls differ"):
        economy.chain_summary(bundle, one, two)
