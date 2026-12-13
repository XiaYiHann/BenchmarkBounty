"""One local demonstration for the 35-second Working MVP slot.

The default mode starts four signed worker processes. The replay flag reads
the archived window. All chain and GPU observations are always historical.
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from bounty.protocol import ROOT, canonical, digest
from subnet.api import case_detail
from subnet.audit import load
from subnet.community import community_snapshot
from subnet.economy import economic_summary
from subnet.exchange import run_window, window_summary
from subnet.infra.analysis import recorded, summarize
from subnet.proof import verify_bundle
from subnet.tasks import INFRA, MATH, RETRIEVAL, require
from subnet.utility.analysis import checked_report

TITLE = "Trusted Evaluation for Everyone."
STAGES = ("Publish", "Challenge", "Verify", "Improve", "Certify", "Use & Trade")


def prepare(bundle):
    """Cross-check the worker round against the archived cases and decision study."""
    result = verify_bundle(bundle)
    summary = window_summary(bundle)
    launch = bundle["market"]["launch"]
    audit = launch["result"]
    before, after = (audit["versions"][v] for v in ("v1", "v2"))
    contract = launch["contract"]
    timing = summarize(recorded())["primary"]
    scores = timing["schedules"]
    ledger = audit["ledger"]
    by_kind = {
        kind: sum(t["amount"] for t in ledger if t["kind"] == kind) / 100
        for kind in ("bounty", "audit")
    }
    require(
        contract["benchmark"]["task"] == INFRA
        and timing["reversal"]
        and timing["differences"] == before["changes"]
        and before["original_positive"] == sum(x["started"] for x in scores.values())
        and after["original_positive"] == sum(x["completed"] for x in scores.values())
        and audit["certificate"]
        and after["coverage"] == 1
        and not after["unresolved"]
        and not after["changes"]
        and after["reviewers"] == 2,
        "Schedule audit differs from the measured workload",
    )
    archival = economic_summary()["window"]
    for key in (
        "demand",
        "jobs",
        "sales_points",
        "replays_not_charged",
        "creator_points",
        "metered_runs",
        "review_cost",
        "reserves_after",
        "miner_points",
        "weights",
    ):
        require(
            canonical(summary[key]) == canonical(archival[key]),
            "Demo and saved economic policy disagree",
        )
    math = case_detail("math")
    require(
        result["offers"][MATH]["certificate"] == math["offer"]["certificate"]
        and [x["task"] for x in result["review_orders"]] == [MATH]
        and result["review_orders"][0]["renewed"],
        "Renewal must follow the older MATH certificate",
    )
    buyer = community_snapshot()["releases"]
    choice = checked_report()
    require(
        all(buyer[t]["v2"]["status"] == "meets_two_team_policy" for t in (MATH, INFRA)),
        "Insufficient historical support for the measured cases",
    )
    return dict(
        schema="benchmark-bounty/demo/v1",
        project="Benchmark Bounty",
        title=TITLE,
        track="Track 1 · Build a Subnet",
        author="EthanXIA",
        mode="archived" if bundle["chain"] else "live_loopback",
        phases=list(STAGES),
        simulated_points=True,
        real_tokens=False,
        field_utility=None,
        worker_keys=len(contract["registry"]),
        validators=1,
        receipt_digest=digest(bundle["market"]),
        window_id=summary["window"],
        infra=dict(
            timing="archived A100 trace",
            prefix=contract["benchmark"]["prefix_tokens"],
            deadline_us=timing["deadline_us"],
            rows=before["covered"],
            scores=scores,
            changes=[before["changes"], after["changes"]],
            payable_roots=len(audit["winners"]),
            budget=contract["budget"] / 100,
            paid=by_kind,
            miner_points=[audit["paid"].get(str(i), 0) / 100 for i in range(1, 5)],
            reviewers=after["reviewers"],
            certificate=audit["certificate"]["id"],
        ),
        math=dict(
            source="published MATH-500 numeric archive",
            rows=math["offer"]["rows"],
            changes=[math["versions"][k]["changes"] for k in ("v1", "v2")],
            certificate=math["offer"]["certificate"],
        ),
        market=dict(
            metered_runs=summary["metered_runs"],
            retry=summary["replays_not_charged"],
            sales=summary["sales_points"],
            publisher=summary["creator_points"],
            review_cost=summary["review_cost"],
            reserve=sum(summary["reserves_after"].values()),
            miner_points=sum(summary["miner_points"].values()),
            jobs=summary["jobs"],
        ),
        lab_choice={
            k: {
                name: row[name]
                for name in ("requests", "completed_delta", "first_token_delta")
            }
            for k, row in choice["by_load"].items()
        },
        community={t: buyer[t]["v2"]["teams"] for t in (INFRA, MATH, RETRIEVAL)},
        historical_localnet=dict(
            netuid=archival["chain"]["netuid"],
            yuma_block=archival["chain"]["yuma_block"],
            anchor=archival["chain"]["commitment_blake2b"],
            verified_calls=archival["chain"]["decoded_calls_per_read"],
            readers=archival["chain"]["readers"],
            miner_incentive=archival["captured_epoch"]["miner_incentive"],
            scope="saved local chain observation, separate from a fresh loopback run",
        ),
    )


def lines(view):
    i, m, trade = view["infra"], view["math"], view["market"]
    chain = view["historical_localnet"]
    rr, serial = (i["scores"][x] for x in ("round_robin", "serial"))
    mode = "LIVE LOOPBACK" if view["mode"] == "live_loopback" else "SIGNED REPLAY"
    marks = view["community"]
    pilot = view["lab_choice"]
    return [
        f"Benchmark Bounty  |  {TITLE}",
        f"{mode}  |  {view['worker_keys']} miners + {view['validators']} validator  |  simulated points",
        "",
        f"01 Publish      {i['prefix']} tokens by {i['deadline_us'] / 1e6:.3f}s  |  {i['budget']:g} points",
        f"02 Challenge    {i['changes'][0]}/{i['rows']} decisions changed  |  {i['payable_roots']} payable cause",
        f"03 Verify       {i['paid']['bounty']:g} discovery + {i['paid']['audit']:g} audit  |  {i['reviewers']} reviewers",
        f"04 Improve      Round-robin vs serial  {rr['started']}:{serial['started']} first token -> {rr['completed']}:{serial['completed']} complete",
        f"05 Certify      v2 open differences {i['changes'][1]}  |  certificate {i['certificate'][:12]}",
        f"06 Use & Trade  {trade['metered_runs']} billed  |  {trade['retry']} retry free  |  {trade['sales']:g} points",
        f"                {trade['publisher']:g} publisher + {trade['review_cost']:g} review + {trade['reserve']:g} reserve",
        f"PASS            {mode}  |  signed market {view['receipt_digest'][:16]}",
        "",
        "ARCHIVE ONLY    verified GPU and localnet records  |  no chain writes",
        f"MATH-500        {m['rows']:,} numeric answers  |  {m['changes'][0]} -> {m['changes'][1]} differences",
        f"Lab replay      on-time gain  {pilot['8']['completed_delta']:+d}/{pilot['8']['requests']} under load  |  {pilot['2']['completed_delta']:+d}/{pilot['2']['requests']} light",
        f"Key sets (v2)   Infra {marks[INFRA]}  |  Math {marks[MATH]}  |  synthetic retrieval {marks[RETRIEVAL]}",
        f"Subtensor dev   NetUID {chain['netuid']}  |  Yuma #{chain['yuma_block']}  |  {chain['verified_calls']} calls x {len(chain['readers'])} readers",
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument(
        "--replay",
        action="store_true",
        help="Use the archived batch without starting workers",
    )
    g.add_argument(
        "--out",
        type=Path,
        help="Save the fresh signed bundle to a new file for later verification",
    )
    p.add_argument(
        "--json", action="store_true", help="Print the machine-readable projection"
    )
    args = p.parse_args()
    if args.out and (args.out.exists() or not args.out.parent.is_dir()):
        p.error("--out needs a fresh filename in an existing directory")
    if args.replay:
        bundle = load(ROOT / "evidence/economy", "window.json")
    else:
        bundle = asyncio.run(asyncio.wait_for(run_window(), 120))
    view = prepare(bundle)
    if args.out:
        with args.out.open("x", encoding="utf-8") as out:
            json.dump(bundle, out, ensure_ascii=False, indent=2)
            out.write("\n")
    if args.json:
        print(json.dumps(view, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines(view)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(f"Demo verification failed ({exc}).", file=sys.stderr)
        raise SystemExit(1)
