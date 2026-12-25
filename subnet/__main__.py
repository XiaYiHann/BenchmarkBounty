"""Start a four-process competition or verify a saved round. No real networks."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

import bittensor as bt

from subnet.localchain import LocalChain
from subnet.market import certificate_active, certificate_id, revoke, run_market
from subnet.proof import FORMAT, check_epoch, verify_bundle, verify_live
from subnet.tasks import MATH, TASKS, require, valid_budget
from subnet.transport import fresh_key, pool


async def compete(
    task,
    seed,
    port=None,
    strategies=None,
    *,
    single_version=None,
    signer=None,
    budget_points=100,
):
    """Use a fresh signer by default, optionally keep the issuer for a withdrawal exercise."""
    key = fresh_key() if signer is None else signer
    with pool(key.ss58_address, strategies) as peers:
        require(
            len({p["pid"] for p in peers.values()}) == 4,
            "Expected four independent workers",
        )
        if port is None:
            market = run_market(
                key,
                peers,
                task,
                seed,
                single_version=single_version,
                budget_points=budget_points,
            )
            proof = None
        else:
            async with LocalChain(port, key) as chain:
                binding = await chain.register(peers)
                market = run_market(
                    key,
                    peers,
                    task,
                    seed,
                    chain=binding,
                    single_version=single_version,
                    budget_points=budget_points,
                )
                proof = await chain.publish(market, peers)
    bundle = dict(format=FORMAT, market=market, chain=proof)
    verify_bundle(bundle)
    return bundle


def summary(bundle):
    doc = bundle["market"]
    proof = bundle["chain"]
    result = doc["result"]
    if "kind" in doc:
        from subnet.exchange import window_summary

        return window_summary(bundle)
    info = dict(
        task=doc["contract"]["benchmark"]["task"],
        order=doc["contract"]["order"],
        verified_exchanges=sum(t["response"] is not None for t in doc["transcript"]),
        changes=[v["changes"] for v in result["versions"].values()],
        recomputed=[v["recomputed"] for v in result["versions"].values()],
        budget_points=doc["contract"]["budget"] / 100,
        simulated_points={u: val / 100 for u, val in result["paid"].items()},
        refund=result["refund"] / 100,
        versions=doc["contract"]["version_order"],
        certificate=certificate_id(result),
        certificate_status="issued_at_snapshot"
        if result["certificate"]
        else "withheld",
        scope="signed market and validator observation"
        if proof
        else "signed HTTP market only",
        local_netuid=proof["binding"]["netuid"] if proof else None,
        captured_epoch=check_epoch(doc, proof) if proof else None,
        real_tokens=False,
    )
    if "audit_spec" in doc["contract"]:
        info["spec_id"] = doc["contract"]["benchmark"]["spec_id"]
        info["spec_digest"] = doc["contract"]["audit_spec"]["spec_digest"]
    return info


def save(path, value):
    if path:
        with path.open("x", encoding="utf-8") as f:
            json.dump(value, f, indent=2, ensure_ascii=False)
            f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=TASKS, default=None)
    parser.add_argument(
        "--spec",
        type=Path,
        help="Declarative JSON AuditSpec file to run instead of a built-in task",
    )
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
    parser.add_argument(
        "--single-version",
        choices=("v1", "v2"),
        help="Audit one release only, refund unspent points",
    )
    parser.add_argument(
        "--example-revocation",
        type=Path,
        help="Emit a signed withdrawal example for a new single v2 demo",
    )
    parser.add_argument(
        "--revocation",
        type=Path,
        help="Check a detached signed withdrawal alongside --verify",
    )
    parser.add_argument(
        "--budget",
        type=int,
        help="Buyer points, 10 to 10000 in steps of 10 (default 100)",
    )
    args = parser.parse_args()
    if args.spec and args.task is not None:
        parser.error("--spec cannot be combined with --task")
    if args.verify and args.spec:
        parser.error("A replay uses the embedded spec from the receipt")
    if args.budget is not None and (not valid_budget(args.budget) or args.verify):
        parser.error("Use a budget of 10 to 10000 in steps of 10 with a new round only")
    if args.verify and (args.single_version or args.example_revocation):
        parser.error("A replay uses the version and issuer from the receipt")
    if args.revocation and not args.verify:
        parser.error("--revocation requires --verify")
    if args.example_revocation and (
        args.single_version != "v2"
        or not args.out
        or args.example_revocation.resolve() == args.out.resolve()
        or args.example_revocation.exists()
        or not args.example_revocation.parent.is_dir()
    ):
        parser.error(
            "--example-revocation needs --single-version v2, --out and a distinct new withdrawal file"
        )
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
        if args.revocation:
            require(
                "kind" not in bundle["market"],
                "Apply a withdrawal to the individual certificate",
            )
            require(
                args.revocation.stat().st_size <= 16384, "Withdrawal record too large"
            )
            statement = json.loads(args.revocation.read_bytes())
            require(
                not certificate_active(bundle["market"], statement),
                "Withdrawal not in force",
            )
            info["certificate_status"] = "revoked"
            info["reason"] = statement["data"]["reason"]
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
        if args.spec:
            from subnet.specs import load_spec

            task = load_spec(args.spec).task_id
        else:
            task = args.task or MATH
        issuer = fresh_key()
        bundle = asyncio.run(
            asyncio.wait_for(
                compete(
                    task,
                    args.seed,
                    args.local_port,
                    single_version=args.single_version,
                    budget_points=args.budget or 100,
                    signer=issuer,
                ),
                360,
            )
        )
        info = summary(bundle)
        save(args.out, bundle)
        if args.example_revocation:
            notice = revoke(
                issuer,
                bundle["market"],
                "Demonstration withdrawal for a new buyer requirement",
            )
            require(
                not certificate_active(bundle["market"], notice),
                "Could not verify withdrawal",
            )
            save(args.example_revocation, notice)
            info["certificate_status"] = "revoked"
            info["reason"] = notice["data"]["reason"]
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
