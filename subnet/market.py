"""Sealed evidence, two independent reviews, a repair gate and local settlement."""

import random
import secrets
from collections import Counter, defaultdict
from itertools import groupby

import bittensor as bt

from bounty.protocol import canonical, digest
from subnet.tasks import (
    bits,
    check_contract,
    contract,
    editions,
    methods,
    published,
    records,
    reference,
    require,
    root_cause,
)
from subnet.transport import BASE, Validator, commitment, receive

SEQUENCE = [
    ("commit", "1", "v1"),
    ("commit", "2", "v1"),
    ("reveal", "1", "v1"),
    ("reveal", "2", "v1"),
    ("audit", "3", "v1"),
    ("audit", "4", "v1"),
    ("audit", "3", "v2"),
    ("audit", "4", "v2"),
]


class FrozenRound(ValueError):
    """No certificate, weights or transfers for this round."""


def freeze_unless(condition, message):
    if not condition:
        raise FrozenRound(message)


def check_reviews(task, v, bundle, challenged, seed, sample_size):
    rows = records(task)
    freeze_unless(set(bundle) == {"3", "4"}, "Missing review")
    entries = bundle["3"], bundle["4"]
    freeze_unless(
        tuple(s["method"] for s in entries) == methods(task),
        "Need two audit methods",
    )
    original = bits(published(task, v))
    for s in entries:
        freeze_unless(
            isinstance(s["labels"], str)
            and len(s["labels"]) == len(rows)
            and set(s["labels"]) <= {"0", "1"},
            "Incomplete audit",
        )
        freeze_unless(
            s["edition"] == v and s["grade_sha256"] == digest(original), "Wrong edition"
        )
        freeze_unless(
            s["changes"] == [i for i, x in enumerate(s["labels"]) if x != original[i]],
            "Invalid difference map",
        )
    labels = entries[0]["labels"]
    freeze_unless(labels == entries[1]["labels"], "Disputed audit")
    disputed = set(entries[0]["changes"])
    samples = set(random.Random(seed).sample(range(len(rows)), sample_size))
    checked = disputed | set(challenged) | samples
    for i in checked:
        freeze_unless(
            reference(task, rows[i]) == (labels[i] == "1"), "Spot check disagrees"
        )
    roots = sorted({root_cause(task, rows[i]) for i in disputed})
    return dict(
        covered=len(labels),
        reviewers=2,
        coverage=1.0,
        original_positive=original.count("1"),
        reviewed_positive=labels.count("1"),
        changes=len(disputed),
        unresolved=roots,
        changed_cases=[rows[i]["id"] for i in sorted(disputed)],
        recomputed=len(checked),
        sample_indices=sorted(samples),
        sample_seed=seed,
        agreement_sha256=digest(labels),
        release_sha256=digest(original),
    )


def validate_round(spec, issuer, log, draws, *, initial=False):
    """Reconstruct the two signed phases, including the cause for reopening review."""
    task = check_contract(spec)
    require(issuer not in spec["registry"].values(), "Validator cannot be a miner")
    order = spec["version_order"]
    require(set(draws) == set(order), "Unexpected audit draws")
    require(not initial or len(order) == 2, "Single-edition audit has no repair phase")
    expected = [(op, uid, order[0]) for op, uid, _ in SEQUENCE[:6]]
    if not initial and len(order) == 2:
        expected.extend(SEQUENCE[6:])
    require(
        [(t["op"], t["uid"], t["version"]) for t in log] == expected,
        "Incomplete or reordered round",
    )
    nonces = bt.http_auth.InMemoryNonceStore()
    sealed = {}
    reveals = {}
    versions = {}
    faults = {}
    repair = None
    rows = records(task)
    index = {r["id"]: i for i, r in enumerate(rows)}
    previous_end = 0
    for (op, v), items in groupby(log, key=lambda t: (t["op"], t["version"])):
        exchanges = list(items)
        round_ends = []
        replies = {}
        for t in exchanges:
            uid = t["uid"]
            miner = spec["registry"][uid]
            req, res = t["request"], t["response"]
            path = BASE + op
            ask = receive(req, path, issuer, miner, nonces, archived=True)
            expected_seal = (
                sealed if op == "reveal" else (repair if v == "v2" else None)
            )
            require(
                ask == dict(contract=spec, uid=uid, version=v, seal=expected_seal),
                "Invalid assignment or missing repair gate",
            )
            sent = int(req["headers"]["X-Bittensor-Nonce"])
            require(
                sent > previous_end,
                "A phase was opened before its dependencies completed",
            )
            if res is None:
                if op == "audit":
                    raise FrozenRound("Missing review. No payment or certificate.")
                faults[uid] = t["fault"]
                continue
            answer = receive(
                res, path + "/result", miner, issuer, nonces, archived=True
            )
            stamp = int(res["headers"]["X-Bittensor-Nonce"])
            require(
                sent <= stamp <= sent + spec["call_timeout"] * 10**9,
                "Invalid response time",
            )
            round_ends.append(stamp)
            require(
                answer["request_hash"] == digest(req)
                and answer["scope"] == digest(spec)
                and answer["uid"] == uid
                and answer["version"] == v,
                "Answer binding failed",
            )
            replies[uid] = answer["result"]
        previous_end = max([previous_end, *round_ends])
        if op == "commit":
            sealed = {
                uid: r.get("commitment")
                for uid, r in replies.items()
                if isinstance(r, dict)
            }
        elif op == "reveal":
            for uid, reply in replies.items():
                if (
                    not isinstance(reply, dict)
                    or commitment(digest(spec), uid, reply) != sealed.get(uid)
                    or not isinstance(reply.get("salt"), str)
                    or len(reply["salt"]) != 64
                    or not isinstance(reply.get("reports"), list)
                    or len(reply["reports"]) > spec["max_reports"]
                ):
                    faults[uid] = "Invalid opening"
                else:
                    reveals[uid] = reply["reports"]
        else:
            require(
                len(draws[v]) == 64 and spec["draw_commitments"][v] == digest(draws[v]),
                "Draw opening differs from precommitment",
            )
            entropy = digest(
                {
                    "scope": digest(spec),
                    "version": v,
                    "opening": draws[v],
                    "signed_reviews": [t["response"] for t in exchanges],
                }
            )
            challenged = {
                index[c["case"]]
                for reports in reveals.values()
                for c in reports
                if isinstance(c, dict)
                and isinstance(c.get("case"), str)
                and c["case"] in index
            }
            versions[v] = check_reviews(
                task,
                v,
                replies,
                challenged if v == order[0] else [],
                entropy,
                spec["sample_size"],
            )
            if len(order) == 2 and v == "v1":
                freeze_unless(
                    bool(versions[v]["unresolved"]),
                    "No reason to reopen this two-version order",
                )
                repair = dict(
                    scope=digest(spec),
                    prior={uid: digest(r) for uid, r in replies.items()},
                    closed_review=digest(versions[v]),
                    target=spec["benchmark"]["graders"]["v2"],
                    affected=versions[v]["changes"],
                    open_roots=versions[v]["unresolved"],
                )
            # An agreed negative audit is still valuable work. It blocks the
            # certificate, while valid contributions remain payable.
    return task, versions, repair, reveals, faults


def allocation(spec, task, versions, reports):
    rows = {r["id"]: r for r in records(task)}
    first = spec["version_order"][0]
    grades = dict(zip(rows, published(task, first), strict=True))
    ledger = []
    claims = []
    winners = {}
    roots = spec["benchmark"]["roots"]
    quota, remainder = divmod(spec["bounty"], len(roots))
    quotas = {root: quota + (i < remainder) for i, root in enumerate(roots)}
    # A sealed batch has three ordered slots. Multiple independent openings
    # in the earliest valid slot share that one root's fixed award.
    for position in range(spec["max_reports"]):
        grouped = defaultdict(list)
        for uid in ("1", "2"):
            entries = reports.get(uid, [])
            if position >= len(entries):
                continue
            c = entries[position]
            key = (
                c.get("case")
                if isinstance(c, dict) and isinstance(c.get("case"), str)
                else None
            )
            entry = dict(uid=uid, slot=position, case=key, status="rejected", root=None)
            claims.append(entry)
            if key not in rows:
                continue
            row = rows[key]
            if (
                c.get("record_sha256") != digest(row)
                or type(c.get("proposed")) is not bool
                or c["proposed"] == grades[key]
                or key not in versions[first]["changed_cases"]
            ):
                continue
            root = root_cause(task, row)
            require(root in quotas, "Unpriced root")
            entry["root"] = root
            if root in winners:
                entry["status"] = "duplicate"
            else:
                grouped[root].append(entry)
        for root, entries in grouped.items():
            winners[root] = [e["uid"] for e in entries]
            share, rem = divmod(quotas[root], len(entries))
            for idx, e in enumerate(entries):
                e["status"] = "shared" if len(entries) > 1 else "first"
                ledger.append(
                    dict(
                        kind="bounty",
                        uid=e["uid"],
                        ref=root + "/" + e["uid"],
                        amount=share + (idx < rem),
                        version=first,
                    )
                )
    for v in spec["version_order"]:
        for u in ("3", "4"):
            ledger.append(
                dict(
                    kind="audit",
                    uid=u,
                    version=v,
                    ref=f"{v}/audit/{u}",
                    amount=spec["audit_per_version_per_uid"],
                )
            )
    amounts = Counter()
    for tx in ledger:
        amounts[tx["uid"]] += tx["amount"]
    total = sum(amounts.values())
    refund = spec["budget"] - total
    require(
        refund >= 0 and len({tx["ref"] for tx in ledger}) == len(ledger),
        "Settlement is not conserved",
    )
    if refund:
        ledger.append(
            dict(
                kind="refund",
                uid="publisher",
                version=spec["version_order"][-1],
                ref="refund",
                amount=refund,
            )
        )
    return dict(
        winners=winners,
        claims=claims,
        ledger=ledger,
        paid=dict(amounts),
        refund=refund,
        balance=0,
        proposed_weights={uid: amt / total for uid, amt in amounts.items()},
    )


def settle(spec, issuer, log, draws):
    task, versions, repair, reports, faults = validate_round(spec, issuer, log, draws)
    payments = allocation(spec, task, versions, reports)
    final = spec["version_order"][-1]
    evidence = dict(
        version=final,
        scope=digest(spec),
        transcript=digest(log),
        decision=digest(versions[final]),
        balance=0,
        issuer=issuer,
        ledger=digest(payments["ledger"]),
    )
    if versions[final]["unresolved"]:
        return dict(
            versions=versions,
            repair=repair,
            faults=faults,
            **payments,
            certificate=None,
            withheld=dict(evidence=evidence, reasons=versions[final]["unresolved"]),
        )
    return dict(
        versions=versions,
        repair=repair,
        faults=faults,
        **payments,
        certificate=dict(evidence=evidence, id=digest(evidence), revoked=None),
    )


def sign_statement(key, payload):
    return dict(data=payload, signature=key.sign(canonical(payload)).hex())


def verify_statement(address, statement):
    pub = bt.sp_core.Keypair(ss58_address=address, crypto_type=bt.CRYPTO_SR25519)
    require(
        pub.verify(canonical(statement["data"]), bytes.fromhex(statement["signature"])),
        "Bad validator certificate",
    )
    return statement["data"]


def certificate_id(result):
    return result["certificate"]["id"] if result["certificate"] is not None else None


def verify_market(doc):
    require(doc["simulation"] is True, "Customer escrow units must be simulated")
    issuer = doc["validator"]
    result = settle(doc["contract"], issuer, doc["transcript"], doc["draw_openings"])
    require(
        digest(doc["result"]) == digest(result),
        "Receipt does not match restored market",
    )
    require(
        verify_statement(issuer, doc["attestation"])
        == dict(
            order=doc["contract"]["order"],
            result=digest(result),
            certificate=certificate_id(result),
        ),
        "Invalid attestation",
    )
    return result


def revoke(key, doc, reason):
    result = verify_market(doc)
    require(result["certificate"] is not None, "Cannot revoke a withheld certificate")
    require(
        key.ss58_address == doc["validator"] and reason.strip(), "Invalid revocation"
    )
    return sign_statement(
        key,
        dict(
            certificate=doc["result"]["certificate"]["id"], revoked=True, reason=reason
        ),
    )


def certificate_active(doc, revocation=None):
    res = verify_market(doc)
    if res["certificate"] is None:
        require(revocation is None, "This audit issued no certificate")
        return False
    if revocation is None:
        return True
    info = verify_statement(doc["validator"], revocation)
    require(
        info["certificate"] == res["certificate"]["id"]
        and info["revoked"] is True
        and info["reason"].strip(),
        "Invalid revocation link",
    )
    return False


def run_market(
    key,
    peers,
    task,
    seed=0,
    chain=None,
    *,
    single_version=None,
    budget_points=100,
    order_id=None,
):
    registry = {uid: p["hotkey"] for uid, p in peers.items()}
    versions = editions(single_version)
    first = versions[0]
    draws = {v: secrets.token_hex(32) for v in versions}
    spec = contract(
        task,
        secrets.token_hex(16) if order_id is None else order_id,
        registry,
        seed,
        {v: digest(n) for v, n in draws.items()},
        chain,
        single_version=single_version,
        budget_points=budget_points,
    )
    actor = Validator(key, peers, spec)
    commits = actor.parallel("commit", ("1", "2"), first)
    actor.parallel(
        "reveal",
        ("1", "2"),
        first,
        seal={
            uid: r.get("commitment")
            for uid, r in commits.items()
            if isinstance(r, dict)
        },
    )
    actor.parallel("audit", ("3", "4"), first)
    if len(versions) == 2:
        _, _, repair, _, _ = validate_round(
            spec, key.ss58_address, actor.log, draws, initial=True
        )
        actor.parallel("audit", ("3", "4"), "v2", seal=repair)
    result = settle(spec, key.ss58_address, actor.log, draws)
    note = sign_statement(
        key,
        dict(
            order=spec["order"],
            result=digest(result),
            certificate=certificate_id(result),
        ),
    )
    receipt = dict(
        contract=spec,
        validator=key.ss58_address,
        transcript=actor.log,
        draw_openings=draws,
        result=result,
        attestation=note,
        simulation=True,
    )
    verify_market(receipt)
    return receipt
