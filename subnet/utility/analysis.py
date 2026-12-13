"""Replay the held-out timing study without loading a model or contacting a chain."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from bounty.protocol import canonical, digest
from subnet.infra.analysis import TRACE_SHA256, recorded, summarize
from subnet.infra.common import PREFIX, ROOT, SCHEDULES, fingerprint
from subnet.tasks import require
from subnet.utility.measure import sources
from subnet.utility.workload import (
    BASE_SHA,
    DEADLINE_US,
    FROZEN,
    bursts,
    prompt,
    schedule,
)

DIRECTORY = ROOT / "evidence" / "utility"
SNAPSHOT = DIRECTORY / "trace.json"
CAPTURE_SHA256 = "e44648fcb767da096719a3f1ceb12a12bf34421690ebe4098d94eda8a8d2f34a"
REPORT = DIRECTORY / "report.json"


def decision():
    """Choose exclusively on the original development study."""
    old = summarize(recorded())["primary"]
    require(
        BASE_SHA == TRACE_SHA256 and old["deadline_us"] == DEADLINE_US, "Contract drift"
    )
    choices = {}
    for need, field in [("first_token", "started"), ("complete_prefix", "completed")]:
        values = {k: v[field] for k, v in old["schedules"].items()}
        require(
            len(set(values.values())) == 2, "No strict preference in original study"
        )
        choices[need] = max(values, key=values.get)
    require(choices == FROZEN, "Original scheduler selection changed")
    return choices


def read_trace(source=SNAPSHOT):
    raw = Path(source).read_bytes()
    if Path(source).resolve() == SNAPSHOT.resolve():
        require(fingerprint(raw) == CAPTURE_SHA256, "Saved timing trace changed")
    return json.loads(raw)


def delivery(record, size, mode):
    """Recover each request's first and 32nd token using the recorded monotonic clock."""
    times = record["arrival_us"]
    require(
        len(times) == PREFIX * size
        and all(type(t) is int and t > 0 for t in times)
        and all(b > a for a, b in zip(times, times[1:])),
        "Missing or out-of-order token arrival",
    )
    events = [[] for _ in range(size)]
    for i, time in zip(schedule(mode, size), times, strict=True):
        events[i].append(time)
    require(all(len(t) == PREFIX for t in events), "Not a full stream")
    return dict(
        first=sum(t[0] <= DEADLINE_US for t in events),
        complete=sum(t[-1] <= DEADLINE_US for t in events),
    )


def validate_row(r, index):
    require(
        set(r)
        == {
            "request",
            "prompt_sha256",
            "input_sha256",
            "input_tokens",
            "token_sha256",
            "tokens",
            "eos_seen",
        }
        and type(r["request"]) is int
        and r["request"] == index
        and r["prompt_sha256"] == fingerprint(prompt(index).encode())
        and type(r["tokens"]) is int
        and r["tokens"] == PREFIX
        and type(r["eos_seen"]) is bool
        and type(r["input_tokens"]) is int
        and r["input_tokens"] > 0
        and all(
            re.fullmatch(r"[a-f0-9]{64}", r[k])
            for k in ("input_sha256", "token_sha256")
        ),
        "Request or generation metadata differs",
    )


def assess(trace):
    chosen = decision()
    old = recorded()
    require(
        trace["source_sha256"] == sources()
        and trace["format"] == "bb-choice/1"
        and trace["base_sha256"] == BASE_SHA
        and trace["chosen"] == chosen
        and trace["deadline_us"] == DEADLINE_US
        and trace["prefix"] == PREFIX
        and trace["source_sha256"]["evidence/vsr/model.sha256"]
        == old["weights_manifest_sha256"]
        and all(
            trace[k] == old[k]
            for k in (
                "model",
                "precision",
                "device",
                "attention",
                "torch",
                "transformers",
            )
        )
        and trace["peak_bytes"] > 0,
        "Different protocol, model, selection or timing environment",
    )
    prior = [r for x in old["runs"] for r in x["rows"]] + old["calibration"]
    forbidden = {r[k] for r in prior for k in ("prompt_sha256", "input_sha256")}
    inputs = set()
    groups = {8: [], 2: []}
    eos = 0
    runs = trace["runs"]
    require(len(runs) == 16, "Incomplete trial")
    for idx, (pair, ids, order) in enumerate(bursts()):
        size = len(ids)
        aligned = runs[2 * idx : 2 * idx + 2]
        require(
            aligned[0]["rows"] == aligned[1]["rows"],
            "Outputs or inputs differ across schedules",
        )
        for j, r in zip(ids, aligned[0]["rows"], strict=True):
            validate_row(r, j)
            require(
                r["input_sha256"] not in inputs
                and r["input_sha256"] not in forbidden
                and r["prompt_sha256"] not in forbidden,
                "Reused input",
            )
            inputs.add(r["input_sha256"])
            eos += int(r["eos_seen"])
        totals = {}
        for r, policy in zip(aligned, order, strict=True):
            require(
                r["schedule"] == policy and r["load"] == size and r["pair"] == pair,
                "Release order changed",
            )
            totals[policy] = delivery(r, size, policy)
        groups[size].append(dict(pair=pair, first_run=order[0], scores=totals))
    require(len(inputs) == 40, "Incorrect number of independent inputs")
    findings = {}
    for size, series in groups.items():
        outcomes = {}
        for sched in SCHEDULES:
            c = Counter()
            for item in series:
                c.update(item["scores"][sched])
            outcomes[sched] = dict(c)
        new = chosen["complete_prefix"]
        base = chosen["first_token"]
        diffs = [
            s["scores"][new]["complete"] - s["scores"][base]["complete"] for s in series
        ]
        delta = outcomes[new]["complete"] - outcomes[base]["complete"]
        require(sum(diffs) == delta, "Aggregate differs from paired comparisons")
        findings[str(size)] = dict(
            requests=size * len(series),
            policies=outcomes,
            completed_delta=delta,
            first_token_delta=outcomes[new]["first"] - outcomes[base]["first"],
            paired_completion_deltas=diffs,
            strict_improvement=delta > 0,
            bursts=series,
        )
    return dict(
        schema="benchmark-bounty/choice/v1",
        selection=chosen,
        deadline_us=DEADLINE_US,
        paired_inputs=len(inputs),
        prefix=PREFIX,
        eos_prefixes=eos,
        model=trace["model"],
        device=trace["device"],
        primary_load=8,
        control_load=2,
        measurements=2 * len(inputs),
        trace_digest=digest(trace),
        base_sha256=BASE_SHA,
        by_load=findings,
        lab_only=True,
        field_utility=None,
        affects_payout=False,
    )


def checked_report():
    view = assess(read_trace())
    require(
        canonical(view) == canonical(json.loads(REPORT.read_bytes())),
        "Saved report is stale",
    )
    return view


def main():
    p = argparse.ArgumentParser(description=__doc__)
    op = p.add_mutually_exclusive_group()
    op.add_argument(
        "--check",
        action="store_true",
        help="Recompute and compare with the repository snapshot",
    )
    op.add_argument("--trace", type=Path, help="Analyze a new compatible capture")
    args = p.parse_args()
    if args.check:
        r = checked_report()
        print("PASS", r["schema"], r["trace_digest"])
        for load, s in r["by_load"].items():
            print(
                f"Load {load} | {s['requests']} paired requests | completion delta {s['completed_delta']:+d} | first-token delta {s['first_token_delta']:+d}"
            )
        return
    print(
        json.dumps(
            assess(read_trace(args.trace or SNAPSHOT)), indent=2, ensure_ascii=False
        )
    )


if __name__ == "__main__":
    main()
