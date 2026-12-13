from concurrent.futures import ThreadPoolExecutor

import pytest

from bounty.audit.validator import evaluate, number
from bounty.ledger import certificate, rewards
from bounty.ledger.service import Store, report, transition
from bounty.protocol import active, digest, publish


def act(o, op, **kw):
    transition(o, op, **kw)
    assert rewards.balance(o) >= 0
    assert (
        sum(e["amount"] for e in o["ledger"]) + rewards.balance(o)
        == o["spec"]["budget"]
    )


def cycle(o):
    act(o, "verify")
    for uid in (3, 4):
        act(o, "audit", uid=uid)
    act(o, "settle")


@pytest.mark.parametrize("budget", [10, 100, 990, 10000])
def test_round(budget):
    o = publish("MiniMath", budget)
    for uid, k in [(1, "Q1A"), (2, "Q2A"), (2, "Q3B")]:
        act(o, "challenge", uid=uid, case=k)
    cycle(o)
    first = active(o)
    assert [x["status"] for x in first["claims"]] == ["first", "duplicate", "rejected"]
    assert first["certificate"] is None and len(first["unresolved"]) == 1
    assert rewards.balance(o) == 15 * budget
    assert all(x["proof"]["sdk_verified"] for x in first["claims"] + first["audits"])
    act(o, "repair")
    assert certificate.metrics(active(o))["coverage"] == 0
    cycle(o)
    assert active(o)["certificate"] and o["closed"] and rewards.balance(o) == 0
    assert rewards.weights(o) == {"1": 0.7, "3": 0.15, "4": 0.15}
    assert sum(r["amount"] for r in o["ledger"] if r["kind"] == "bounty") == 70 * budget
    assert len(o["ledger"]) == 5
    assert [x["accepted"] for x in active(o)["rows"].values()] == [True] * 5 + [False]
    cert = active(o)["certificate"]
    assert digest(cert["evidence"]) == cert["id"]
    with pytest.raises(ValueError):
        act(o, "settle")
    act(o, "revoke", reason="simulated new defect")
    assert cert["revoked"] and cert["id"] == digest(cert["evidence"])
    with pytest.raises(ValueError):
        act(o, "revoke", reason="again")
    assert len(o["ledger"]) == 5


def test_no_defect_early_exit_and_refund():
    o = publish("Clean", 100, "v2")
    act(o, "challenge", uid=2, case="Q3B")
    cycle(o)
    assert o["ledger"][-1]["amount"] == 8500
    assert rewards.weights(o) == {"3": 0.5, "4": 0.5}
    assert active(o)["claims"][0]["status"] == "rejected"
    o = publish("Empty", 100)
    act(o, "close")
    assert o["ledger"][0]["amount"] == 10000 and not rewards.weights(o)


def test_no_claim_does_not_hide_issue():
    o = publish("Test", 100)
    cycle(o)
    assert not active(o)["certificate"]
    act(o, "repair")
    cycle(o)
    assert o["ledger"][-1]["amount"] == 7000


def test_disallowed():
    o = publish("Test", 100)
    act(o, "challenge", case="Q1A", uid=1)
    with pytest.raises(ValueError):
        act(o, "close")
    act(o, "verify")
    for uid, labels in [
        (1, None),
        (3, {}),
        (4, dict.fromkeys(active(o)["rows"], True)),
    ]:
        with pytest.raises(ValueError):
            act(o, "audit", uid=uid, labels=labels)
    act(o, "audit", uid=3)
    with pytest.raises(ValueError):
        act(o, "audit", uid=3)
    with pytest.raises(ValueError):
        act(o, "settle")
    assert not o["ledger"]
    with pytest.raises(ValueError):
        act(o, "repair")
    o["spec"]["budget"] = 0
    with pytest.raises(ValueError):
        act(o, "audit", uid=4)


def test_concurrent_settlement(tmp_path):
    db = Store(tmp_path / "demo.db")
    o = db.create("test", 100, "v2")
    for op, uid in [("verify", None), ("audit", 1), ("audit", 2)]:
        o = db.update(o["id"], o["revision"], op, uid=uid)

    def submit(_):
        try:
            db.update(o["id"], o["revision"], "settle")
            return True
        except ValueError:
            return False

    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(submit, range(2))) == 1
    snapshot = report(db.read(o["id"]))
    assert snapshot["closed"] and len(snapshot["ledger"]) == 3
    assert snapshot["balance"] == 0


@pytest.mark.parametrize(
    "s", ["", "3/0", "1+2", "inf", "1e-3", "1/2/3", "0.25 units", "1" * 100]
)
def test_malformed(s):
    with pytest.raises(ValueError):
        number(s)


def test_exact():
    assert number("1/3") != number("0.333333")
    assert number("0.25") == number("1/4")
    spec = publish("test", 100)["spec"]
    for v, want in [("v1", [1, 2]), ("v2", [3, 2])]:
        assert [
            sum(r["accepted"] for r in evaluate(spec, v).values() if r["model"] == m)
            for m in "AB"
        ] == want
