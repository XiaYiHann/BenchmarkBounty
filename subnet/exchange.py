"""A single simulated clearing window, backed by real signed evaluation work.

The publisher, sponsor and consumer keys are separate demo roles. This is a
replayable economic experiment. It never collects money, sells access or
infers customer utility from usage. All amounts are integer hundredths.
"""

import argparse
import asyncio
import json
import secrets
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from pathlib import Path

from bounty.protocol import ROOT, digest
from subnet.discovery import SOURCES, capability, inspect_offer
from subnet.localchain import LocalChain
from subnet.market import (
    certificate_active,
    revoke,
    run_market,
    sign_statement,
    verify_market,
    verify_statement,
)
from subnet.proof import FORMAT, check_epoch, verify_bundle
from subnet.tasks import (
    INFRA,
    MATH,
    RETRIEVAL,
    bits,
    grade,
    manifest,
    records,
    require,
)
from subnet.transport import fresh_key, pool

WINDOW = "funded-window/2"
# SHA-256 over canonical JSON. A replacement receipt needs a new price sheet
# and fresh authorization even if a catalog file keeps the same name.
IMPORTS = {
    MATH: "45ead881c316e1275ad244239e7d3da8fa6690ede52f06df9c0731655ab9b5b8",
    RETRIEVAL: "b4c3c856920e741010ae443527eaa6c5eb45c4e2c0d70b95ccb53a8d9057bb08",
}
DEMO_DEMAND = (5, 5, 1)
# Illustrative terms, independent of the 70/30 split inside an audit order.
TERMS = dict(
    unit="hundredths of one simulated point",
    launch=10000,
    buyer_opening=3000,
    price=1000,
    creator=800,
    renewal=200,
    min_buyers=5,
    review_budget=1000,
    review_slots=1,
    renewal_scope="prior inventory only, disjoint review team",
)
ORDER = (INFRA, MATH, RETRIEVAL)


def terms():
    return dict(TERMS)


def policy(window, validator, registry, publisher, sponsor, buyers, chain=None):
    require(
        set(registry) == {"1", "2", "3", "4"} and 1 <= len(buyers) <= 16,
        "Bad participant set",
    )
    everyone = [publisher, sponsor, validator, *registry.values(), *buyers]
    require(
        len(everyone) == len(set(everyone)),
        "Participant overlap, including self-purchase",
    )
    require(
        len(window) == 32 and all(c in "0123456789abcdef" for c in window),
        "Invalid clearing window",
    )
    doc = dict(
        window=window,
        validator=validator,
        registry=registry,
        publisher=publisher,
        sponsor=sponsor,
        buyers=buyers,
        terms=terms(),
        imports=dict(IMPORTS),
        simulation=True,
    )
    if chain is not None:
        doc["chain"] = chain
    return doc


def publication(spec):
    return dict(
        action="publish",
        scope=digest(spec),
        releases={t: digest(manifest(t)) for t in ORDER},
    )


def commission(spec):
    return dict(
        action="commission",
        scope=digest(spec),
        task=INFRA,
        benchmark=digest(manifest(INFRA)),
        budget=TERMS["launch"],
        versions=["v1", "v2"],
    )


def sale_offer(task, source, revocation=None):
    doc = source["market"]
    if task != INFRA:
        # Verified development snapshots are the starting inventory. No
        # repeat bounty is created by importing one.
        require("kind" not in doc, "A window cannot certify itself")
        inspected = inspect_offer(source, revocation)
        require(inspected["task"] == task, "Ineligible asset")
        active = inspected["active_at_snapshot"]
    else:
        active = certificate_active(doc, revocation)
    release = doc["contract"]["benchmark"]
    result = doc["result"]
    certificate = result["certificate"]
    require(
        release["task"] == task
        and certificate
        and certificate["evidence"]["version"] == "v2",
        "Offer needs a matching v2 certificate",
    )
    asset = dict(
        task=task,
        version="v2",
        need=asdict(capability(task, doc["contract"])),
        data=release["records_sha256"],
        grader=release["graders"]["v2"],
    )
    return dict(
        asset=asset,
        asset_id=digest(asset),
        certificate=certificate["id"],
        active_at_snapshot=active,
        prior_inventory=task in IMPORTS,
        prior_changes=result["versions"].get("v1", {}).get("changes"),
        rows=release["rows"],
    )


def inventory(spec, launch, withdrawals):
    require(set(withdrawals) <= set(ORDER), "Unknown withdrawal")
    require(all(isinstance(v, dict) for v in withdrawals.values()), "Missing notice")
    offered = {INFRA: sale_offer(INFRA, {"market": launch}, withdrawals.get(INFRA))}
    team = {spec["validator"], *spec["registry"].values()}
    for task, expected in IMPORTS.items():
        source = json.loads((ROOT / SOURCES[task]).read_bytes())
        require(
            digest(source) == expected == spec["imports"][task],
            "Imported certificate snapshot changed",
        )
        previous = source["market"]
        prior_team = {previous["validator"], *previous["contract"]["registry"].values()}
        require(
            prior_team.isdisjoint(team | set(spec["buyers"])),
            "Prior workers cannot review or purchase their own audit",
        )
        offered[task] = sale_offer(task, source, withdrawals.get(task))
    return offered


def authorization(spec, offer, buyer):
    """One purchase per buyer and frozen workload in this window."""
    return dict(
        action="evaluate",
        window=digest(spec),
        buyer=buyer,
        task=offer["asset"]["task"],
        asset_id=offer["asset_id"],
        certificate=offer["certificate"],
        price=TERMS["price"],
    )


def evaluate(offer):
    """Actually run the approved grader on fixed outputs, without fresh inference."""
    scope = offer["asset"]
    task = scope["task"]
    rows = records(task)
    require(
        scope["version"] == "v2" and digest(rows) == scope["data"],
        "Frozen inputs changed",
    )
    labels = grade(task, "v2")
    check = digest(bits(labels))
    require(
        check == scope["grader"] and len(labels) == len(rows), "Grader output changed"
    )
    groups = {}
    for row, positive in zip(rows, labels, strict=True):
        group = row.get("schedule", "all")
        score = groups.setdefault(group, dict(passed=0, issued=0))
        score["issued"] += 1
        score["passed"] += int(positive)
    return dict(scores=groups, grader_digest=check, rows=len(rows), new_inference=False)


def meter(spec, offers, requests):
    """Rebuild accepted charges. Invalid authorizations abort before publishing."""
    opening = TERMS["buyer_opening"]
    t = TERMS
    require(len(requests) <= 256, "Too many requests for a window")
    accounts = {k: opening for k in spec["buyers"]}
    sales = {}
    counts = Counter()
    reserve = Counter()
    earned = 0
    hits = 0
    for signed in requests:
        buyer = signed["data"]["buyer"]
        require(
            buyer in accounts and buyer != spec["publisher"],
            "Buyer is not an independent demo identity",
        )
        auth = verify_statement(buyer, signed)
        task = auth["task"]
        require(task in offers, "No matching offer")
        offer = offers[task]
        require(offer["active_at_snapshot"], "Withdrawn certificate")
        require(
            digest(auth) == digest(authorization(spec, offer, buyer)),
            "Incorrect scope, certificate or price",
        )
        key = digest([spec["window"], buyer, offer["asset_id"]])
        if key in sales:
            hits += 1
            continue
        require(accounts[buyer] >= t["price"], "Insufficient simulated balance")
        # The entire projection is produced before the buyer is charged.
        result = evaluate(offer)
        sales[key] = dict(
            run_id=key,
            buyer=buyer,
            task=task,
            certificate=offer["certificate"],
            price=t["price"],
            creator=t["creator"],
            renewal=t["renewal"],
            delivery=result,
        )
        accounts[buyer] -= t["price"]
        earned += t["creator"]
        reserve[task] += t["renewal"]
        counts[task] += 1
    require(
        earned + sum(reserve.values()) + sum(accounts.values())
        == opening * len(accounts),
        "Usage ledger is not balanced",
    )
    return dict(
        sales=list(sales.values()),
        replays=hits,
        balances=accounts,
        creator_income=earned,
        revenue=len(sales) * t["price"],
        reserves={k: reserve[k] for k in ORDER},
        demand={k: counts[k] for k in ORDER},
    )


def priorities(offers, usage, spent=()):
    """Order only independently funded work. A certificate alone earns nothing."""
    pending = []
    used = set(spent)
    for task in ORDER:
        o = offers[task]
        if not o["prior_inventory"] or not o["active_at_snapshot"]:
            continue
        recent = [
            x for x in usage["sales"] if x["task"] == task and x["run_id"] not in used
        ]
        buyers = {x["buyer"] for x in recent}
        budget = sum(r["renewal"] for r in recent)
        if len(buyers) < TERMS["min_buyers"] or budget < TERMS["review_budget"]:
            continue
        pending.append(
            dict(
                task=task,
                buyers=len(buyers),
                prior_changes=o["prior_changes"],
                rows=o["rows"],
                available=budget,
                budget=TERMS["review_budget"],
                asset_id=o["asset_id"],
                funding=[r["run_id"] for r in recent],
            )
        )
    return sorted(
        pending,
        key=lambda x: (
            -x["buyers"],
            -Fraction(x["prior_changes"], x["rows"]),
            -x["available"],
            x["task"],
        ),
    )


def job_id(spec, grant):
    return digest({"window": digest(spec), "funding": grant})[:32]


def verify_job(spec, job, grant, task, versions):
    contract = job["contract"]
    require(
        job["validator"] == spec["validator"]
        and contract["registry"] == spec["registry"],
        "Workers changed inside a clearing window",
    )
    require(
        contract["order"] == job_id(spec, grant)
        and contract["budget"] == grant["budget"]
        and contract["version_order"] == versions
        and contract["benchmark"] == manifest(task)
        and contract.get("chain") == spec.get("chain"),
        "Order is not bound to the funded grant",
    )
    return verify_market(job)


def contributions(results):
    """Pool integer earnings first. Normalizing per order overpays small jobs."""
    gross = Counter()
    for r in results:
        gross.update(r["paid"])
    total = sum(gross.values())
    require(
        total > 0 and all(v > 0 for v in gross.values()),
        "No accepted work for this window",
    )
    return dict(gross), {k: amount / total for k, amount in gross.items()}


def intake(spec, seller, approval, launch, requests, withdrawals):
    require(
        verify_statement(spec["publisher"], seller) == publication(spec),
        "Unsigned product terms",
    )
    grant = verify_statement(spec["sponsor"], approval)
    require(digest(grant) == digest(commission(spec)), "Unfunded launch")
    first = verify_job(spec, launch, grant, INFRA, ["v1", "v2"])
    stock = inventory(spec, launch, withdrawals)
    usage = meter(spec, stock, requests)
    jobs = priorities(stock, usage)[: TERMS["review_slots"]]
    return first, stock, usage, jobs


def settle_window(spec, seller, approval, launch, requests, reviews, withdrawals):
    first, stock, usage, jobs = intake(
        spec, seller, approval, launch, requests, withdrawals
    )
    require(len(reviews) == len(jobs), "Expected exactly the funded reviews")
    remaining = dict(usage["reserves"])
    applied = set()
    results = [first]
    lineage = []
    for job, doc in zip(jobs, reviews, strict=True):
        task = job["task"]
        require(not applied.intersection(job["funding"]), "A run funded two reviews")
        applied.update(job["funding"])
        require(remaining[task] >= job["budget"], "Review overdraft")
        r = verify_job(spec, doc, job, task, ["v2"])
        results.append(r)
        remaining[task] -= job["budget"] - r["refund"]
        lineage.append(
            dict(
                task=task,
                order=doc["contract"]["order"],
                funded=job["budget"],
                paid=sum(r["paid"].values()),
                returned=r["refund"],
                previous=stock[task]["certificate"],
                renewed=r["certificate"]["id"] if r["certificate"] else None,
            )
        )
    paid, weights = contributions(results)
    require(
        sum(remaining.values())
        + usage["creator_income"]
        + sum(paid.values())
        + first["refund"]
        == usage["revenue"] + TERMS["launch"],
        "Window is not conserved",
    )
    return dict(
        usage=usage,
        offers=stock,
        priority=jobs,
        review_orders=lineage,
        pending=priorities(stock, usage, applied),
        reserves=remaining,
        launch_refund=first["refund"],
        paid=paid,
        proposed_weights=weights,
        field_utility=None,
    )


def verify_window(doc):
    require(
        doc["kind"] == WINDOW and doc["simulation"] is True,
        "Not a demo clearing window",
    )
    spec = doc["contract"]
    require(
        digest(spec)
        == digest(
            policy(
                spec["window"],
                doc["validator"],
                spec["registry"],
                spec["publisher"],
                spec["sponsor"],
                spec["buyers"],
                spec.get("chain"),
            )
        ),
        "Unexpected issuance or pricing",
    )
    signed = verify_statement(doc["validator"], doc["attestation"])
    body = {k: v for k, v in doc.items() if k != "attestation"}
    require(
        signed == {"window": spec["window"], "digest": digest(body)},
        "Window signature mismatch",
    )
    derived = settle_window(
        spec,
        doc["publication"],
        doc["commission"],
        doc["launch"],
        doc["requests"],
        doc["reviews"],
        doc["withdrawals"],
    )
    require(
        digest(derived) == digest(doc["result"]),
        "Clearing result differs from the signed work",
    )
    return derived


def check_demand(counts):
    require(
        len(counts) == len(ORDER)
        and all(type(n) is int and 0 <= n <= 16 for n in counts),
        "Expected three customer counts, each from 0 through 16",
    )


def build_window(
    validator, peers, chain=None, *, demand=DEMO_DEMAND, withdraw_launch=False
):
    check_demand(demand)
    seller, sponsor = fresh_key(), fresh_key()
    buyers = [fresh_key() for _ in range(max(TERMS["min_buyers"], *demand))]
    spec = policy(
        secrets.token_hex(16),
        validator.ss58_address,
        {u: p["hotkey"] for u, p in peers.items()},
        seller.ss58_address,
        sponsor.ss58_address,
        [b.ss58_address for b in buyers],
        chain,
    )
    listing = sign_statement(seller, publication(spec))
    approval = sign_statement(sponsor, commission(spec))

    def work(grant, task, edition):
        return run_market(
            validator,
            peers,
            task,
            chain=chain,
            single_version=edition,
            budget_points=grant["budget"] // 100,
            order_id=job_id(spec, grant),
        )

    launch = work(approval["data"], INFRA, None)
    withdrawals = {}
    if withdraw_launch:
        withdrawals[INFRA] = revoke(
            validator, launch, "Demo withdrawal before the first sale"
        )
    stock = inventory(spec, launch, withdrawals)
    # Customers skip unavailable products. The meter also rejects a signed
    # request for an unavailable product if supplied directly.
    requests = []
    for t, count in zip(ORDER, demand, strict=True):
        if not stock[t]["active_at_snapshot"]:
            continue
        for buyer in buyers[:count]:
            requests.append(
                sign_statement(buyer, authorization(spec, stock[t], buyer.ss58_address))
            )
    if requests:
        requests.append(requests[0])
    _, _, _, jobs = intake(spec, listing, approval, launch, requests, withdrawals)
    reviews = [work(grant, grant["task"], "v2") for grant in jobs]
    result = settle_window(
        spec, listing, approval, launch, requests, reviews, withdrawals
    )
    body = dict(
        kind=WINDOW,
        simulation=True,
        validator=validator.ss58_address,
        contract=spec,
        publication=listing,
        commission=approval,
        launch=launch,
        withdrawals=withdrawals,
        requests=requests,
        reviews=reviews,
        result=result,
    )
    return {
        **body,
        "attestation": sign_statement(
            validator, {"window": spec["window"], "digest": digest(body)}
        ),
    }


async def run_window(port=None, *, demand=DEMO_DEMAND, withdraw_launch=False):
    check_demand(demand)
    issuer = fresh_key()
    with pool(issuer.ss58_address) as peers:
        require(len({p["pid"] for p in peers.values()}) == 4, "Expected four processes")
        if port is None:
            doc = build_window(
                issuer, peers, demand=demand, withdraw_launch=withdraw_launch
            )
            proof = None
        else:
            async with LocalChain(port, issuer) as chain:
                binding = await chain.register(peers)
                doc = build_window(
                    issuer,
                    peers,
                    binding,
                    demand=demand,
                    withdraw_launch=withdraw_launch,
                )
                proof = await chain.publish(doc, peers)
    bundle = dict(format=FORMAT, market=doc, chain=proof)
    verify_bundle(bundle)
    return bundle


def window_summary(bundle):
    doc = bundle["market"]
    result = doc["result"]
    usage = result["usage"]
    proof = bundle["chain"]
    return dict(
        window=doc["contract"]["window"],
        simulated=True,
        real_tokens=False,
        unit="points",
        metered_runs=len(usage["sales"]),
        replays_not_charged=usage["replays"],
        demand=usage["demand"],
        withdrawn=list(doc["withdrawals"]),
        sales_points=usage["revenue"] / 100,
        creator_points=usage["creator_income"] / 100,
        retained_before_reviews=sum(usage["reserves"].values()) / 100,
        jobs=[e["task"] for e in result["priority"]],
        waitlist=[e["task"] for e in result["pending"]],
        review_cost=sum(r["paid"] for r in result["review_orders"]) / 100,
        reserves_after={t: v / 100 for t, v in result["reserves"].items()},
        initial_audit_budget=doc["contract"]["terms"]["launch"] / 100,
        miner_points={u: v / 100 for u, v in result["paid"].items()},
        weights=result["proposed_weights"],
        local_netuid=proof["binding"]["netuid"] if proof else None,
        captured_epoch=check_epoch(doc, proof) if proof else None,
        field_utility=None,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--local-port",
        type=int,
        help="Write one aggregate row on the pinned disposable loopback development chain",
    )
    p.add_argument(
        "--out", type=Path, required=True, help="A new file for the signed window"
    )
    p.add_argument(
        "--demand",
        type=int,
        nargs=3,
        metavar=("INFRA", "MATH", "RETRIEVAL"),
        default=DEMO_DEMAND,
        help="Distinct demo buyers per product (0–16). Default 5 5 1",
    )
    p.add_argument(
        "--withdraw-launch",
        action="store_true",
        help="Sign and honor a withdrawal of the new certificate before sales",
    )
    args = p.parse_args()
    if args.out.exists() or not args.out.parent.is_dir():
        p.error("Use a fresh output path under an existing directory")
    try:
        check_demand(args.demand)
    except ValueError as e:
        p.error(str(e))
    bundle = asyncio.run(
        asyncio.wait_for(
            run_window(
                args.local_port,
                demand=args.demand,
                withdraw_launch=args.withdraw_launch,
            ),
            360,
        )
    )
    with args.out.open("x") as out:
        json.dump(bundle, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps(window_summary(bundle), indent=2))


if __name__ == "__main__":
    main()
