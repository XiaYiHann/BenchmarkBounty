"""Offline replay of the shipped desktop and localnet observations."""

import json
from pathlib import Path

from bounty.protocol import ROOT
from subnet.calls import CALLS
from subnet.infra.analysis import recorded, summarize
from subnet.proof import (
    block_id,
    check_epoch,
    check_observation,
    check_timeline,
    valid_hash,
    verify_bundle,
)
from subnet.tasks import INFRA, MATH, RETRIEVAL, require

EXAMPLES = ROOT / "evidence" / "subnet"


def validate_reader(bundle, read, *, decoded=False):
    """Cross-check a recorded read with a signed snapshot. This does not contact a node."""
    chain = bundle["chain"]
    doc = bundle["market"]
    tx = chain["transactions"]
    obs = read["current_observation"]
    require(
        read["netuid"] == chain["binding"]["netuid"]
        and read["read_hash"] == obs["read_hash"]
        and read["finalized"] == obs["read_at"] >= chain["read_at"],
        "Wrong reader chain or block",
    )
    hashes = {t["block_hash"] for t in tx} | {
        chain["initial"]["read_hash"],
        chain["read_hash"],
    }
    require(
        read["historical_hashes_checked"] == len(hashes)
        and read["historical_states_checked"] == 2,
        "Both historical states and their hashes must have been checked",
    )
    check_observation(doc, obs)
    check_timeline(doc, obs, [block_id(t) for t in tx])
    for k in ("commitment", "identity", "raw_u16", "uids", "hotkeys"):
        require(obs[k] == chain[k], f"Reader and signed evidence disagree on {k}")
    if obs["state"]["Active"][chain["binding"]["validator_uid"]]:
        epoch = check_epoch(doc, obs)
        if "current_epoch" in read:
            require(epoch == read["current_epoch"], "Wrong epoch summary")
    else:
        require(
            read.get("current_epoch") is None,
            "Inactive validator has no current performance claim",
        )
    if decoded:
        entries = read["decoded_extrinsics"]
        require(
            len(entries) == len(tx) == len({e["hash"] for e in entries}),
            "Expected all decoded calls",
        )
        for t, e in zip(tx, entries, strict=True):
            require(
                t["extrinsic_id"] == e["extrinsic_id"]
                and t["action"] == e["action"]
                and valid_hash(e["hash"])
                and (e["module"], e["function"]) == CALLS[t["action"]],
                "Reader decoded unexpected calls",
            )
            if t["action"] in ("set_weights", "commit_certificate_and_ledger"):
                require(
                    e["signer"] == doc["validator"], "Unknown validator in call record"
                )


def load(folder, name):
    return json.loads((Path(folder) / name).read_bytes())


def audit_examples(folder=EXAMPLES):
    primary = load(folder, "localnet.json")
    infra = Path(folder).parent / "infra"
    report = summarize(recorded())
    require(
        load(infra, "report.json") == report,
        "The timing report differs from the source observations",
    )
    examples = [
        ("MATH-500 · run A", primary, MATH),
        ("MATH-500 · run B", load(folder, "archive/math.json"), MATH),
        ("Retrieval · run B", load(folder, "archive/retrieval.json"), RETRIEVAL),
        ("Retrieval · HTTP", load(folder, "retrieval.json"), RETRIEVAL),
        ("Inference · run B", load(infra, "localnet.json"), INFRA),
    ]
    seen = set()
    data = []
    for name, bundle, task in examples:
        result = verify_bundle(bundle)
        doc = bundle["market"]
        proof = bundle["chain"]
        spec = doc["contract"]
        require(
            spec["benchmark"]["task"] == task and spec["order"] not in seen,
            "Duplicate or wrong example",
        )
        seen.add(spec["order"])
        require(
            len(doc["transcript"]) == 8
            and all(t["response"] for t in doc["transcript"]),
            "Example is missing a signed reply",
        )
        require(
            result["paid"]
            == (
                {"1": 7000, "3": 1500, "4": 1500}
                if task == MATH
                else {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
            ),
            "Example settlement changed",
        )
        require(
            [result["versions"][v]["changes"] for v in ("v1", "v2")]
            == [
                {MATH: 84, RETRIEVAL: 4, INFRA: report["primary"]["differences"]}[task],
                0,
            ],
            "Expected full initial audit and a clean re-audit",
        )
        if name.endswith("HTTP"):
            require(proof is None, "Unexpected chain on the loopback-only demo")
        elif name.endswith("run A"):
            validate_reader(bundle, load(folder, "readback.json"))
        else:
            if task == INFRA:
                a, b = load(infra, "readback.json"), load(infra, "second-read.json")
                require(
                    report["primary"]["reversal"] and len(result["winners"]) == 1,
                    "Unverified inference claim",
                )
            else:
                reads = load(
                    folder,
                    "archive/"
                    + ("math" if task == MATH else "retrieval")
                    + ".reads.json",
                )
                a, b = reads["client_a"], reads["client_b"]
            for client in (a, b):
                validate_reader(bundle, client, decoded=True)
            require(
                a["decoded_extrinsics"] == b["decoded_extrinsics"]
                and a["read_hash"] != b["read_hash"],
                "Expected matching decoded calls from distinct reads",
            )
        data.append(
            dict(
                case=name,
                netuid=proof["binding"]["netuid"] if proof else None,
                changes=result["versions"]["v1"]["changes"],
                roots=len(result["winners"]),
                simulated_points=[
                    result["paid"].get(str(i), 0) / 100 for i in range(1, 5)
                ],
                yuma_block=proof["state"]["LastYumaStepBlock"] if proof else None,
                read_at=proof["read_at"] if proof else None,
                certificate=result["certificate"]["id"],
            )
        )
    first, second = [x[1]["market"] for x in examples[:2]]
    require(
        first["contract"]["benchmark"] == second["contract"]["benchmark"]
        and first["result"]["versions"]["v1"]["changed_cases"]
        == second["result"]["versions"]["v1"]["changed_cases"],
        "MATH task or disputed set differs across runs",
    )

    def identities(d):
        return {d["validator"], *d["contract"]["registry"].values()}

    require(
        identities(first).isdisjoint(identities(second)),
        "Expected separate development identities",
    )
    return data


if __name__ == "__main__":
    from subnet.economy import economic_summary

    rows = audit_examples()
    print(
        "OFFLINE · 5 baseline orders, 2 single releases, 1 funded window and 2 controls · simulated points"
    )
    for r in rows:
        print(
            f"{r['case']:<20} NetUID {r['netuid'] or '–'}   Δ{r['changes']} → 0   "
            f"{r['roots']} root(s)   points {r['simulated_points']}   Yuma #{r['yuma_block'] or '–'}"
        )
    economy = economic_summary()
    for name, order in economy["separate_orders"].items():
        print(
            f"Separate {name}          NetUID {order['chain']['netuid']}   {order['at_issuance']}"
            f"   paid {order['paid']}   refund {order['refund']}"
        )
    batch = economy["window"]
    print(
        f"Funded window        NetUID {batch['local_netuid']}   {batch['metered_runs']} runs"
        f"   {batch['review_cost']} review spend   Yuma #{batch['chain']['yuma_block']}"
    )
    print(
        "PASS · Signed orders, two offline controls and saved reader logs agree. No live RPC checks were requested."
    )
