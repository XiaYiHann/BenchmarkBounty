"""Verify the shipped settlement examples and re-create their public JSON view.

These snapshots describe local development chains and synthetic customers.
The issuer signs each observation. The additional reader logs are recordings,
not independent signatures or a replacement for querying the original node.
"""

import argparse
import json
from pathlib import Path

from bounty.protocol import ROOT, canonical, digest
from subnet.audit import load, validate_reader
from subnet.exchange import ORDER, WINDOW, window_summary
from subnet.market import certificate_active, certificate_id
from subnet.proof import block_id, check_epoch, verify_bundle
from subnet.tasks import INFRA, require

BASE = ROOT / "evidence"
STATIC = BASE / "economy" / "summary.json"
SCHEMA = "benchmark-bounty/economy/v1"


def chain_summary(bundle, *readers):
    """Validate each recorded read and compare all decoded calls across reads."""
    chain = bundle["chain"]
    require(chain and readers, "Expected a development chain and a saved read")
    for r in readers:
        validate_reader(bundle, r, decoded=True)
        require(
            r["decoded_extrinsics"] == readers[0]["decoded_extrinsics"],
            "Decoded calls differ across readers",
        )
    heights = [r["finalized"] for r in readers]
    require(heights == sorted(set(heights)), "Need distinct later reader blocks")
    return dict(
        network="local",
        instance="B",
        netuid=chain["binding"]["netuid"],
        runtime=chain["runtime"],
        weights_block=block_id(chain["transactions"][-2]),
        commitment_block=chain["commitment"]["block"],
        commitment_blake2b=chain["commitment_blake2b"],
        yuma_block=chain["state"]["LastYumaStepBlock"],
        captured_at=chain["read_at"],
        captured_hash=chain["read_hash"],
        incentive=chain["state"]["Incentive"],
        emission_raw=chain["state"]["Emission"],
        readers=heights,
        historical_states_per_read=readers[0]["historical_states_checked"],
        decoded_calls_per_read=len(readers[0]["decoded_extrinsics"]),
        calls_digest=digest(readers[0]["decoded_extrinsics"]),
    )


def single_order(folder, edition):
    bundle = load(folder, edition + ".json")
    result = verify_bundle(bundle)
    doc = bundle["market"]
    spec = doc["contract"]
    require(
        spec["benchmark"]["task"] == INFRA and spec["version_order"] == [edition],
        "Unexpected single-release example",
    )
    status = result["versions"][edition]
    active = certificate_active(doc)
    require(active == (edition == "v2"), "Unexpected issuance decision")
    notice = load(folder, "revoked.json") if active else None
    require(
        not certificate_active(doc, notice),
        "Expected no usable certificate after notice",
    )
    return dict(
        receipt=f"evidence/settlement/{edition}.json",
        order=spec["order"],
        task=INFRA,
        release=edition,
        scope=digest(spec["benchmark"]),
        changes=status["changes"],
        covered=status["covered"],
        unresolved=status["unresolved"],
        at_issuance="issued" if active else "withheld",
        with_example_notice="revoked" if notice else "withheld",
        example_notice="evidence/settlement/revoked.json" if notice else None,
        certificate=certificate_id(result),
        signed_exchanges=sum(t["response"] is not None for t in doc["transcript"]),
        budget=spec["budget"] / 100,
        paid=sum(result["paid"].values()) / 100,
        refund=result["refund"] / 100,
        balance=result["balance"] / 100,
        miner_points={str(i): result["paid"].get(str(i), 0) / 100 for i in range(1, 5)},
        ledger_digest=digest(result["ledger"]),
        chain=chain_summary(bundle, load(folder, edition + ".read.json")),
        captured_epoch=check_epoch(doc, bundle["chain"]),
    )


def window_view(bundle, readers):
    result = verify_bundle(bundle)
    doc = bundle["market"]
    require(doc.get("kind") == WINDOW, "Expected a funded window")
    spec = doc["contract"]
    terms = spec["terms"]
    usage = result["usage"]
    jobs = [doc["launch"], *doc["reviews"]]
    chain = chain_summary(bundle, *readers)
    portfolio = {}
    for task in ORDER:
        offer = result["offers"][task]
        runs = [r for r in usage["sales"] if r["task"] == task]
        if not offer["active_at_snapshot"]:
            state = "withdrawn"
        elif not offer["prior_inventory"]:
            state = "new_this_window"
        elif any(row["task"] == task for row in result["priority"]):
            state = "reviewed"
        elif any(row["task"] == task for row in result["pending"]):
            state = "waitlisted"
        else:
            state = "below_threshold"
        portfolio[task] = dict(
            review_state=state,
            distinct_buyers=len({x["buyer"] for x in runs}),
            v2_scores=runs[0]["delivery"]["scores"] if runs else None,
            certificate_at_sale=offer["certificate"],
            gross=sum(x["price"] for x in runs) / 100,
            reserve_before=usage["reserves"][task] / 100,
            reserve_after=result["reserves"][task] / 100,
        )
    opening = terms["launch"] + terms["buyer_opening"] * len(spec["buyers"])
    closing = {
        "buyers": sum(usage["balances"].values()),
        "sponsor": result["launch_refund"],
        "publisher": usage["creator_income"],
        "reserve": sum(result["reserves"].values()),
        "miners": sum(result["paid"].values()),
    }
    require(sum(closing.values()) == opening, "Simulation balances do not reconcile")
    return dict(
        **window_summary(bundle),
        receipt="evidence/economy/window.json",
        signed_exchanges=sum(
            t["response"] is not None for job in jobs for t in job["transcript"]
        ),
        sponsor_approved_buyer_keys=len(spec["buyers"]),
        distinct_buyer_keys=len({x["buyer"] for x in usage["sales"]}),
        new_inference=False,
        price=terms["price"] / 100,
        publisher_per_run=terms["creator"] / 100,
        reserve_per_run=terms["renewal"] / 100,
        min_buyers=terms["min_buyers"],
        review_slots=terms["review_slots"],
        opening_total=opening / 100,
        closing={k: v / 100 for k, v in closing.items()},
        portfolio=portfolio,
        reviews=[
            dict(
                task=r["task"],
                order=r["order"],
                previous=r["previous"],
                renewed=r["renewed"],
                committed=r["funded"] / 100,
                paid=r["paid"] / 100,
                returned=r["returned"] / 100,
            )
            for r in result["review_orders"]
        ],
        chain=chain,
    )


def offline_controls(folder):
    controls = {}
    for name in ("empty", "withdraw"):
        bundle = load(folder, name + ".json")
        verify_bundle(bundle)
        require(bundle["chain"] is None, "Expected an offline control")
        controls[name] = dict(
            receipt=f"evidence/economy/{name}.json",
            **window_summary(bundle),
        )
    empty, withdrawn = controls["empty"], controls["withdraw"]
    require(
        empty["metered_runs"] == 0
        and not empty["jobs"]
        and empty["sales_points"] == empty["review_cost"] == 0,
        "Unfunded review",
    )
    require(
        withdrawn["withdrawn"] == [INFRA]
        and withdrawn["demand"][INFRA] == 0
        and len(withdrawn["jobs"]) == len(withdrawn["waitlist"]) == 1,
        "Expected one withdrawal and a scarce review slot",
    )
    return controls


def economic_summary(base=BASE):
    cases = {v: single_order(base / "settlement", v) for v in ("v1", "v2")}
    require(cases["v1"]["scope"] == cases["v2"]["scope"], "Different workloads")
    folder = base / "economy"
    batch = window_view(
        load(folder, "window.json"),
        [load(folder, n) for n in ("readback.json", "second-read.json")],
    )
    require(
        len({c["chain"]["netuid"] for c in (*cases.values(), batch)}) == 3,
        "Expected three separate subnet runs",
    )
    return dict(
        schema=SCHEMA,
        scope="single validator per independent local run, simulated points and buyers",
        demand_observed_in_market=False,
        field_utility=None,
        real_tokens=False,
        separate_orders=cases,
        window=batch,
        offline_controls=offline_controls(folder),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="Write the verified view to a new file")
    group.add_argument(
        "--check",
        action="store_true",
        help="Compare the shipped summary with the raw receipts",
    )
    args = parser.parse_args()
    view = economic_summary()
    if args.check:
        require(
            canonical(json.loads(STATIC.read_bytes())) == canonical(view),
            "Stale economy summary",
        )
        window = view["window"]
        print("PASS", SCHEMA, digest(view))
        print(
            f"Local NetUID {window['local_netuid']} | {window['metered_runs']} metered runs | "
            f"{window['closing']['miners']} simulated points to miners | Yuma #{window['chain']['yuma_block']}"
        )
        return
    data = json.dumps(view, indent=2, ensure_ascii=False)
    if args.out:
        with args.out.open("x", encoding="utf-8") as out:
            out.write(data + "\n")
    else:
        print(data)


if __name__ == "__main__":
    main()
