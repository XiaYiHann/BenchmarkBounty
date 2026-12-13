"""Frozen order inputs and version-local evidence."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
ACTORS = {1: "Nova", 2: "Atlas", 3: "Iris", 4: "Orion"}


def now():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def canonical(obj):
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def load(name):
    return json.loads((ROOT / "benchmarks" / (name + ".json")).read_text())


def publish(name, budget, version="v1", dataset="mini"):
    from bounty.math500 import vsr

    if (
        version not in ("v1", "v2")
        or type(budget) is not int
        or not 10 <= budget <= 10000
        or budget % 10
    ):
        raise ValueError("预算须为 10–10000 的整十积分。")
    if not 1 <= len(name.strip()) <= 48:
        raise ValueError("请输入 1–48 字的任务名。")
    spec = dict(
        name=name.strip(), buyer="Publisher", budget=budget * 100, start=version
    )
    if dataset == vsr.DATASET:
        spec.update(vsr.contract())
    elif dataset == "mini":
        spec.update(items=load("math"), v1=load("v1"), v2=load("v2"))
    else:
        raise ValueError("未知任务来源。")
    return dict(
        id=uuid4().hex,
        created=now(),
        spec=spec,
        commitment=digest(spec),
        version=version,
        versions={version: fresh()},
        ledger=[],
        events=[],
        closed=False,
        revision=0,
    )


def fresh():
    return dict(
        claims=[],
        audits=[],
        checked=False,
        settled=False,
        unresolved=[],
        certificate=None,
    )


def active(order):
    return order["versions"][order["version"]]
