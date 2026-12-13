"""Independently check one completed two-version VSR order against public records.

These are offline signature and accounting checks, not network authentication.
The signers are simulated and not bound to any real-world identity or subnet.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from bittensor import CRYPTO_SR25519, http_auth, sp_core

from bounty.ledger import commerce
from bounty.math500 import vsr
from bounty.protocol import ACTORS, canonical, digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def signature(proof, expected):
    h = proof["headers"]
    require(
        proof["payload"] == expected and proof["payload_hash"] == digest(expected),
        "Wrong signed content",
    )
    require(
        h["X-Bittensor-Hotkey"] == proof["hotkey"]
        and h["X-Bittensor-Receiver"] == proof["validator"]
        and h["X-Bittensor-Version"] == "1"
        and proof["uid"] == expected["uid"],
        "Unexpected signer",
    )
    message = http_auth.build_payload(
        scheme="sr25519",
        method="POST",
        path="/benchmark-bounty/" + expected["role"],
        body=canonical(expected),
        nonce_ns=int(h["X-Bittensor-Nonce"]),
        sender_ss58=proof["hotkey"],
        receiver_ss58=proof["validator"],
    )
    pub = sp_core.Keypair(ss58_address=proof["hotkey"], crypto_type=CRYPTO_SR25519)
    require(
        pub.verify(
            message, bytes.fromhex(h["X-Bittensor-Signature"].removeprefix("0x"))
        ),
        "Signature mismatch",
    )


def check(data):
    # This verifier covers the flagship two-version order. Incomplete, cancelled
    # and single-version orders cannot be mistaken for this final receipt.
    spec = data["spec"]
    require(
        data["version"] == "v2"
        and {str(k): v for k, v in ACTORS.items()}
        == {str(k): v for k, v in data["actors"].items()}
        and data["units"] == "hundredths of a simulated point",
        "Actor table or unit mismatch",
    )
    require(
        data["closed"] and data["simulated"] and spec["start"] == "v1",
        "Need a completed two-version local order",
    )
    require(digest(spec) == data["commitment"], "Order commitment mismatch")
    require(
        all(spec.get(k) == v for k, v in vsr.contract().items()), "Unrecognized policy"
    )
    require(
        data["balance"] == 0 and set(data["versions"]) == {"v1", "v2"},
        "Unclosed ledger",
    )
    require(
        data["revision"] == len(data["events"])
        and [e["revision"] for e in data["events"]]
        == list(range(1, data["revision"] + 1)),
        "Incomplete events",
    )
    summary = vsr.summary(spec)
    total = spec["budget"]
    require(
        type(total) is int and 1000 <= total <= 1000000 and total % 1000 == 0,
        "Invalid budget",
    )
    ledger = []
    signers = {}
    signed = 0
    validators = set()
    referenced_events = set()
    phases = []
    for v in ("v1", "v2"):
        state = data["versions"][v]
        rows = vsr.inspect(spec, v)
        verdicts = {k: r["expected"] for k, r in rows.items()}
        require(
            state["decisions_sha256"] == digest(rows) and state["size"] == len(rows),
            "Version hash mismatch",
        )
        require(
            state["rows"] == {k: r for k, r in rows.items() if r["mismatch"]}
            and state["analysis"] == summary,
            "Evidence mismatch",
        )
        require(
            state["checked"]
            and state["settled"]
            and state["external"] == vsr.external(spec),
            "Audit unavailable",
        )
        require(
            vsr.cross_check(vsr.scope(spec)) == verdicts, "Cross-product check failed"
        )
        reporters = set()
        counts = Counter()
        phases.extend([(v, "challenge")] * len(state["claims"]))
        phases.extend([(v, "verify"), (v, "audit"), (v, "audit"), (v, "settle")])
        if v == "v1":
            phases.append((v, "repair"))
        winner = None
        prev = 0
        for kind, entries in (
            ("challenge", state["claims"]),
            ("audit", state["audits"]),
        ):
            for item in entries:
                uid = item["uid"]
                proof = item["proof"]
                validators.add(proof["validator"])
                require(proof["sdk_verified"] is True, "Failed SDK check")
                rev = proof["payload"]["revision"]
                require(rev not in referenced_events, "Reused event")
                referenced_events.add(rev)
                require(
                    prev < rev <= data["revision"] and uid in ACTORS, "Bad event order"
                )
                prev = rev
                event = data["events"][rev - 1]
                require(
                    (event["uid"], event["version"], event["action"]) == (uid, v, kind),
                    "Event mismatch",
                )
                payload = {
                    "role": kind,
                    "order": data["id"],
                    "commitment": data["commitment"],
                    "version": v,
                    "revision": rev,
                    "uid": uid,
                }
                if kind == "challenge":
                    reporters.add(uid)
                    counts[uid] += 1
                    require(counts[uid] <= 3, "Exceeded submission cap")
                    key = item["case"]
                    require(event["case"] == key and uid in (1, 2), "Unknown challenge")
                    row = rows[key]
                    observed = {
                        k: x
                        for k, x in row.items()
                        if k not in ("mismatch", "expected")
                    }
                    payload.update(
                        case=key, observed=observed, proposed=not row["accepted"]
                    )
                    status = "rejected"
                    if row["mismatch"]:
                        require(item["root"] == vsr.CAUSE, "Unexpected root")
                        status = "duplicate" if winner else "first"
                        if not winner:
                            winner = uid
                            ledger.append(
                                (v, "bounty", uid, total * 70 // 100, vsr.CAUSE)
                            )
                    require(item["status"] == status, "Incorrect challenge decision")
                else:
                    require(
                        uid not in reporters
                        and item["verified"]
                        and item["labels"] == verdicts,
                        "Invalid or partial review",
                    )
                    payload.update(
                        labels_sha256=digest(verdicts),
                        decisions_sha256=digest(rows),
                        method=item["method"],
                    )
                    ledger.append(
                        (v, "audit", uid, total * 30 // 400, f"{v}/audit/{uid}")
                    )
                signature(proof, payload)
                require(
                    signers.setdefault(uid, proof["hotkey"]) == proof["hotkey"],
                    "Actor changed during order",
                )
                signed += 1
        require(
            len(state["audits"]) == 2 and len({a["uid"] for a in state["audits"]}) == 2,
            "Insufficient reviewers",
        )
        require(
            [a["method"] for a in state["audits"]]
            == ["decimal-cross-product", "Math-Verify"],
            "Expected both checkers",
        )
    # Accept any number of preliminary recomputations before a further claim.
    events = data["events"]
    start = next(
        (i for i, e in enumerate(events) if e["action"] in commerce.ACTIONS),
        len(events),
    )
    # Local keys rotate when the process restarts. Keep roles disjoint
    # across sessions and pin one signer per role within a session.
    sessions = {}
    roles = {key: uid for uid, key in signers.items()}
    receivers = validators.copy()
    for i in range(start, len(events)):
        event = events[i]
        require(event["action"] in commerce.ACTIONS, "Unexpected post-sale action")
        commerce.process(data, event, events[:i], event.get("buyer"), verify=signature)
        require(len({p["validator"] for p in event["proofs"]}) == 1, "Mixed session")
        for proof in event["proofs"]:
            uid, key, receiver = proof["uid"], proof["hotkey"], proof["validator"]
            receivers.add(receiver)
            require(
                proof["sdk_verified"] is True
                and roles.setdefault(key, uid) == uid
                and sessions.setdefault((receiver, uid), key) == key,
                "Signer role changed",
            )
    require(not receivers.intersection(roles), "Self verification")
    actions = [(e["version"], e["action"]) for e in events[:start]]
    effective = [
        action
        for i, action in enumerate(actions)
        if not (
            action[1] == "verify"
            and i + 1 < len(actions)
            and actions[i + 1] == (action[0], "challenge")
        )
    ]
    require(effective == phases, "Invalid event sequence")
    require(
        len(validators) == 1 and not validators.intersection(signers.values()),
        "Inconsistent validator",
    )
    require(len(signers) == len(set(signers.values())), "Duplicate simulated signer")
    remaining = total - sum(e[3] for e in ledger)
    if remaining:
        ledger.append(("v2", "refund", 0, remaining, "refund"))
    require(
        ledger
        == [
            (t["version"], t["kind"], t["uid"], t["amount"], t["ref"])
            for t in data["ledger"]
        ],
        "Unexpected transfer",
    )
    totals = Counter()
    for _, kind, uid, amount, _ in ledger:
        if kind != "refund":
            totals[uid] += amount
    require(
        data["proposed_weights"]
        == {str(u): x / sum(totals.values()) for u, x in totals.items()},
        "Incorrect weights",
    )
    first = data["versions"]["v1"]
    final = data["versions"]["v2"]
    cert = final["certificate"]
    require(
        first["certificate"] is None and first["unresolved"] == [vsr.CAUSE],
        "Invalid v1",
    )
    require(
        cert and cert["revoked"] is None and not final["unresolved"],
        "No currently valid certificate in this snapshot",
    )
    e = cert["evidence"]
    require(
        digest(e) == cert["id"]
        and e["scope"] == data["commitment"]
        and e["order"] == data["id"]
        and e["audit_hash"] == digest(final["audits"])
        and e["version"] == "v2"
        and e["decisions"] == len(rows)
        and e["grader"] == spec["v2"]["grader"]
        and e["decisions_sha256"] == digest(rows)
        and e["metrics"] == {"coverage": 1.0, "auditors": 2, "unresolved": 0},
        "Certificate mismatch",
    )
    base = {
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
    require(digest(base) == data["snapshot_sha256"], "Snapshot hash mismatch")
    return {
        **({"market": commerce.summary(events)} if start < len(events) else {}),
        "verified_local_snapshot": True,
        "order": data["id"],
        "signed_submissions": signed,
        "decisions_per_version": len(rows),
        "payments": {ACTORS[u]: x / 100 for u, x in totals.items()},
        "refund": remaining / 100,
        "balance": 0,
        "projection": spec["projection_sha256"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    print(
        json.dumps(check(json.loads(parser.parse_args().receipt.read_text())), indent=2)
    )


if __name__ == "__main__":
    main()
