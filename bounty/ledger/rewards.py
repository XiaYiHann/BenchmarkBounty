"""Money is simulated. All transfers use integer hundredths of one point."""

from bounty.protocol import now


def balance(order):
    return order["spec"]["budget"] - sum(r["amount"] for r in order["ledger"])


def post(order, uid, kind, cents, ref):
    if (
        cents <= 0
        or cents > balance(order)
        or any(e["ref"] == ref for e in order["ledger"])
    ):
        raise ValueError("禁止重复结算或超支。")
    order["ledger"].append(
        dict(
            uid=uid,
            kind=kind,
            amount=cents,
            ref=ref,
            version=order["version"],
            at=now(),
        )
    )


def settle(order, state):
    if state["settled"] or len(state["audits"]) != 2:
        raise ValueError("需要两份独立审计，且每版本只可结算一次。")
    budget = order["spec"]["budget"]
    for claim in state["claims"]:
        if claim["status"] == "first":
            post(order, claim["uid"], "bounty", budget * 70 // 100, claim["root"])
    for audit in state["audits"]:
        uid = audit["uid"]
        post(order, uid, "audit", budget * 30 // 400, f"{order['version']}/audit/{uid}")
    state["settled"] = True


def close(order):
    remaining = balance(order)
    if remaining:
        post(order, 0, "refund", remaining, "refund")
    order["closed"] = True


def weights(order):
    # One point represents one verified contribution unit, not one chain token.
    totals = {}
    for r in order["ledger"]:
        if r["kind"] != "refund":
            totals[r["uid"]] = totals.get(r["uid"], 0) + r["amount"]
    return {str(uid): val / sum(totals.values()) for uid, val in sorted(totals.items())}
