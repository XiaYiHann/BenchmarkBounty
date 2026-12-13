from bounty.audit.validator import evaluate
from bounty.protocol import digest, now


def metrics(state):
    size = state.get("size", 6)
    valid = [a for a in state["audits"] if len(a["labels"]) == size and a["verified"]]
    return dict(
        coverage=len({k for a in valid for k in a["labels"]}) / size,
        auditors=len({a["uid"] for a in valid}),
        unresolved=len(state["unresolved"]),
    )


def issue(order, state):
    m = metrics(state)
    if (
        m["coverage"] < 1
        or m["auditors"] < 2
        or m["unresolved"]
        or not state["settled"]
    ):
        raise ValueError("认证条件不足。")
    version = order["version"]
    rows = evaluate(order["spec"], version)
    expected = {k: r["expected"] for k, r in rows.items()}
    if any(a["labels"] != expected for a in state["audits"]):
        raise ValueError("审计证据不完整。")
    if any(r["mismatch"] for r in rows.values()):
        raise ValueError("评分偏差尚未解决。")
    evidence = dict(
        order=order["id"],
        version=version,
        scope=order["commitment"],
        decisions=len(rows),
        grader=order["spec"][version]["grader"],
        decisions_sha256=digest(rows),
        audit_hash=digest(state["audits"]),
        metrics=m,
        at=now(),
    )
    state["certificate"] = dict(id=digest(evidence), evidence=evidence, revoked=None)


def revoke(state, reason):
    cert = state["certificate"]
    if not cert or cert["revoked"] or not reason.strip():
        raise ValueError("缺少有效证书或撤销理由。")
    state["unresolved"].append(reason)
    cert["revoked"] = dict(at=now(), reason=reason)
