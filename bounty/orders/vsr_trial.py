"""Run the actual benchmark order through the same transactions used by the UI."""

import argparse
import json
import tempfile
from pathlib import Path

from bounty.ledger.service import Store, report
from bounty.math500 import vsr
from bounty.protocol import ACTORS, active, digest

DEFAULT_CLAIMS = ((1, vsr.FEATURED), (2, vsr.DUPLICATE), (2, vsr.NEGATIVE))


def execute(db, *, submissions=DEFAULT_CLAIMS, name="MATH-500 · VSR"):
    order = db.create(name, 100, "v1", vsr.DATASET)

    def apply(op, **opts):
        nonlocal order
        order = db.update(order["id"], order["revision"], op, **opts)

    for uid, case in submissions:
        apply("challenge", uid=uid, case=case)
    for version in ("v1", "v2"):
        if version == "v2":
            apply("repair")
        apply("verify")
        for uid in (3, 4):
            apply("audit", uid=uid)
        apply("settle")
    return report(db.read(order["id"]))


def brief(result):
    v1 = result["versions"]["v1"]
    state = active(result)
    return dict(
        order=result["id"],
        commitment=result["commitment"],
        projection=result["spec"]["projection_sha256"],
        analysis=v1["analysis"],
        checks=v1["external"],
        decisions={v: s["decisions_sha256"] for v, s in result["versions"].items()},
        status={c["case"]: c["status"] for c in v1["claims"]},
        credit=[
            (t["version"], ACTORS.get(t["uid"], "publisher"), t["amount"] / 100)
            for t in result["ledger"]
        ],
        proposed_weights=result["proposed_weights"],
        remaining=result["balance"] / 100,
        audit_hashes={
            v: [digest(a["labels"]) for a in s["audits"]]
            for v, s in result["versions"].items()
        },
        certified=state["certificate"]["evidence"]["metrics"]
        if state["certificate"]
        else None,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--save-local",
        action="store_true",
        help="Keep the finished order in this app's database.",
    )
    parser.add_argument("--receipt", type=Path, help="Write to a new JSON file.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        result = execute(Store() if args.save_local else Store(Path(d) / "orders.db"))
    if args.receipt:
        with args.receipt.open("x", encoding="utf-8") as out:
            json.dump(result, out, ensure_ascii=False, sort_keys=True)
    print(json.dumps(brief(result), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
