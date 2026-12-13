"""Start a four-process competition or verify a saved round. No real networks."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

import bittensor as bt

from subnet.localchain import LocalChain
from subnet.market import run_market
from subnet.proof import FORMAT, check_epoch, verify_bundle, verify_live
from subnet.tasks import MATH, TASKS, require
from subnet.transport import fresh_key, pool


async def compete(task, seed, port=None, strategies=None):
    key = fresh_key()
    with pool(key.ss58_address, strategies) as peers:
        require(
            len({p["pid"] for p in peers.values()}) == 4,
            "Expected four independent workers",
        )
        if port is None:
            market = run_market(key, peers, task, seed)
            proof = None
        else:
            async with LocalChain(port, key) as chain:
                binding = await chain.register(peers)
                market = run_market(key, peers, task, seed, chain=binding)
                proof = await chain.publish(market, peers)
    bundle = dict(format=FORMAT, market=market, chain=proof)
    verify_bundle(bundle)
    return bundle


def summary(bundle):
    doc = bundle["market"]
    proof = bundle["chain"]
    result = doc["result"]
    return dict(
        task=doc["contract"]["benchmark"]["task"],
        order=doc["contract"]["order"],
        verified_exchanges=sum(t["response"] is not None for t in doc["transcript"]),
        changes=[v["changes"] for v in result["versions"].values()],
        recomputed=[v["recomputed"] for v in result["versions"].values()],
        simulated_points={u: val / 100 for u, val in result["paid"].items()},
        refund=result["refund"] / 100,
        certificate=result["certificate"]["id"],
        scope="signed market and validator observation"
        if proof
        else "signed HTTP market only",
        local_netuid=proof["binding"]["netuid"] if proof else None,
        captured_epoch=check_epoch(doc, proof) if proof else None,
        real_tokens=False,
    )


def save(path, value):
    if path:
        with path.open("x", encoding="utf-8") as f:
            json.dump(value, f, indent=2, ensure_ascii=False)
            f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=TASKS, default=MATH)
    parser.add_argument(
        "--seed", type=int, default=0, help="Candidate order, 0 through 999"
    )
    parser.add_argument(
        "--out", type=Path, help="New JSON receipt or read-only verification result"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--verify",
        type=Path,
        help="Replay a saved receipt and never write to the chain",
    )
    mode.add_argument(
        "--local-port",
        type=int,
        help="Create a subnet on a fresh, disposable Subtensor --chain dev node",
    )
    parser.add_argument(
        "--live-port",
        type=int,
        help="With --verify, compare the receipt to this loopback RPC",
    )
    parser.add_argument(
        "--archive",
        action="store_true",
        help="Require both historical states and all decoded calls on the specified --live-port",
    )
    args = parser.parse_args()
    if args.archive and args.live_port is None:
        parser.error("--archive requires --verify and --live-port")
    if args.live_port is not None and args.verify is None:
        parser.error("--live-port requires --verify")
    if args.local_port is not None and not args.out:
        parser.error("--local-port requires --out to preserve the receipt")
    if not 0 <= args.seed <= 999:
        parser.error("seed outside 0–999")
    if args.out and (args.out.exists() or not args.out.parent.is_dir()):
        parser.error("--out must be a new file in an existing directory")
    if args.verify:
        require(
            args.verify.stat().st_size <= 1024 * 1024,
            "Receipt exceeds the built-in task limit",
        )
        bundle = json.loads(args.verify.read_bytes())
        verify_bundle(bundle)
        info = summary(bundle)
        if args.live_port is not None:
            readback = asyncio.run(
                asyncio.wait_for(
                    verify_live(args.live_port, bundle, archive=args.archive), 170
                )
            )
            info["live"] = {
                k: v
                for k, v in readback.items()
                if k not in {"current_observation", "decoded_extrinsics"}
            }
            info["live"]["decoded_extrinsics_checked"] = len(
                readback["decoded_extrinsics"]
            )
            save(args.out, readback)
        else:
            save(args.out, info)
    else:
        bundle = asyncio.run(
            asyncio.wait_for(compete(args.task, args.seed, args.local_port), 360)
        )
        info = summary(bundle)
        save(args.out, bundle)
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        IndexError,
        AttributeError,
        KeyError,
        OSError,
        RuntimeError,
        bt.http_auth.AuthError,
    ) as exc:
        print("Round or verification failed:", str(exc), file=sys.stderr)
        raise SystemExit(1)
