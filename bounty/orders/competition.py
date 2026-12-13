"""Two deterministic local challengers, with a shared evidence and reward ledger."""

import argparse
import json
import tempfile
from pathlib import Path

from bounty.ledger.service import Store
from bounty.math500 import vsr
from bounty.orders.vsr_trial import execute
from experiment.selection import METHODS, propose

MINERS = METHODS[:-1]


def proposals(left, right, seed):
    if (
        left not in MINERS
        or right not in MINERS
        or type(seed) is not int
        or not 0 <= seed <= 999
    ):
        raise ValueError("Choose two registered strategies and a seed from 0 to 999.")
    # Only the original records and matching rule are available to selectors.
    pool = vsr.scope(vsr.contract())
    orders = {1: propose(pool, left, seed, 3), 2: propose(pool, right, seed, 3)}
    turns = (1, 2) if seed % 2 == 0 else (2, 1)
    return [(uid, orders[uid][i]) for i in range(3) for uid in turns]


def compete(db, left="random", right="round_robin", seed=0):
    return execute(
        db,
        submissions=proposals(left, right, seed),
        name=f"VSR #{seed} · {left}/{right}",
    )


def result(order):
    c = order["versions"]["v1"]["claims"]
    return dict(
        id=order["id"],
        race=order["spec"]["name"],
        claims=[(r["uid"], r["case"], r["status"]) for r in c],
        transfers=[(t["uid"], t["kind"], t["amount"] / 100) for t in order["ledger"]],
        remaining=order["balance"] / 100,
        certificate=order["versions"]["v2"]["certificate"]["id"],
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--nova", choices=MINERS, default="random")
    p.add_argument("--atlas", choices=MINERS, default="round_robin")
    p.add_argument("--seed", type=int, choices=range(1000), metavar="0..999", default=0)
    p.add_argument("--receipt", type=Path)
    p.add_argument("--save-local", action="store_true")
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        order = compete(
            Store() if args.save_local else Store(Path(d) / "race.db"),
            args.nova,
            args.atlas,
            args.seed,
        )
    if args.receipt:
        with args.receipt.open("x") as f:
            json.dump(order, f, ensure_ascii=False, indent=2)
    print(json.dumps(result(order), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
