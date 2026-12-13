"""One local sales window per certificate. Amounts are hundredths of a point."""

from bounty.audit import miner, validator
from bounty.math500 import vsr
from bounty.protocol import active, digest

BUYERS = tuple(f"Buyer-{i}" for i in range(1, 6))
PRICE, CREATOR, OPENING = 1000, 800, 3000
REVIEWERS = ((5, "decimal-cross-product"), (6, "Math-Verify"))
FEE = 75
ACTIONS = ("purchase", "reaudit")


def summary(events):
    sales = [e for e in events if e["action"] == "purchase"]
    review = next((e for e in events if e["action"] == "reaudit"), None)
    n = len(sales)
    paid = len(REVIEWERS) * FEE if review else 0
    return {
        "buyers": [b for b in BUYERS if b not in {s["buyer"] for s in sales}],
        "sales": n,
        "revenue": n * PRICE,
        "creator": n * CREATOR,
        "paid": paid,
        "reserve": n * (PRICE - CREATOR) - paid,
        "result": sales[-1]["result"] if sales else None,
        "review": review["job"] if review else None,
    }


def process(order, event, history, buyer=None, verify=None):
    cert = active(order)["certificate"]
    if (
        not order["closed"]
        or not cert
        or cert["revoked"]
        or active(order)["unresolved"]
    ):
        raise ValueError("需要有效的限定认证。")
    spec = order["spec"]
    rows = (
        vsr.inspect(spec, order["version"], fresh=True)
        if vsr.real(spec) and not verify
        else validator.evaluate(spec, order["version"])
    )
    evidence = cert["evidence"]
    if (
        digest(evidence) != cert["id"]
        or evidence["order"] != order["id"]
        or evidence["version"] != order["version"]
        or evidence["scope"] != order["commitment"]
        or digest(rows) != evidence["decisions_sha256"]
        or any(r["mismatch"] for r in rows.values())
    ):
        raise ValueError("评测与认证范围不符。")
    market = summary(history)
    fields = {
        "order": order["id"],
        "certificate": cert["id"],
        "version": order["version"],
        "revision": event["revision"],
        "at": event["at"],
        "action": event["action"],
    }
    payloads = []
    if event["action"] == "purchase":
        if buyer not in market["buyers"]:
            raise ValueError("请选择尚未购买的模拟用户。")
        result = {
            "accepted": sum(r["accepted"] for r in rows.values()),
            "total": len(rows),
            "decisions_sha256": digest(rows),
        }
        fields.update(
            buyer=buyer,
            debit=PRICE,
            wallet=OPENING - PRICE,
            creator=CREATOR,
            reserve_credit=PRICE - CREATOR,
            result=result,
        )
        payloads.append(dict(fields, role="delivery", uid=7))
    elif event["action"] == "reaudit":
        if market["buyers"] or market["review"] or market["reserve"] < 1000:
            raise ValueError("需五位不同买家，且每批收入仅可使用一次。")
        funding = [digest(e) for e in history if e["action"] == "purchase"]
        fields.update(
            job=digest(funding),
            funding=funding,
            locked=1000,
            returned=1000 - len(REVIEWERS) * FEE,
            payments={str(u): FEE for u, _ in REVIEWERS},
        )
        labels = {k: r["accepted"] for k, r in rows.items()}
        if not verify:
            (vsr.math_result if vsr.real(spec) else validator.math_verify).cache_clear()
        for uid, method in REVIEWERS:
            if miner.audit_labels(spec, method) != labels:
                raise ValueError("复审分歧，本次不结算。")
            payloads.append(
                dict(
                    fields,
                    role="reaudit",
                    uid=uid,
                    method=method,
                    labels_sha256=digest(labels),
                )
            )
    else:
        raise ValueError("未知评测操作。")
    if verify:
        proofs = event["proofs"]
        if event != dict(fields, proofs=proofs) or len(
            {p["hotkey"] for p in proofs}
        ) != len(payloads):
            raise ValueError("Invalid commerce receipt")
        for proof, payload in zip(proofs, payloads, strict=True):
            verify(proof, payload)
    else:
        event.update(fields, proofs=[miner.receipt(p["uid"], p) for p in payloads])
