"""Validate the captured timing trace and compare two evaluation contracts."""

import argparse
import json
import re
from functools import lru_cache
from pathlib import Path

from .common import (
    PREFIX,
    RELEASES,
    ROOT,
    SCHEDULES,
    SIZE,
    fingerprint,
    median8,
    policy_order,
    prompt,
)

TRACE = ROOT / "evidence" / "infra" / "trace.json"
TRACE_SHA256 = "0d319badd1b9db18547a995de099623c557f0a944e7a077556ab8d7f70293589"
METADATA = {
    "format": "bb-fixed-decode/1",
    "model": "Qwen3-8B",
    "prefix": PREFIX,
    "requests_per_release": SIZE,
    "precision": "BF16",
    "attention": "sdpa",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def validate_row(row, j):
    need(
        set(row)
        == {
            "request",
            "prompt_sha256",
            "input_sha256",
            "tokens",
            "eos_seen",
            "token_sha256",
            "first_us",
            "end_us",
        },
        "Unexpected fields in timing measurement",
    )
    need(
        row["request"] == j
        and row["tokens"] == PREFIX
        and type(row["eos_seen"]) is bool,
        "Wrong request or length",
    )
    need(row["prompt_sha256"] == fingerprint(prompt(j).encode()), "Prompt hash changed")
    need(
        all(
            re.fullmatch("[0-9a-f]{64}", row[k])
            for k in ["input_sha256", "token_sha256"]
        ),
        "Invalid token digest",
    )
    need(
        type(row["first_us"]) is int
        and type(row["end_us"]) is int
        and 0 < row["first_us"] < row["end_us"],
        "Impossible token arrival times",
    )


def validate(trace):
    need(
        all(trace[k] == value for k, value in METADATA.items()),
        "Wrong timing experiment",
    )
    pins = {
        "protocol_sha256": "subnet/infra/PLAN.md",
        "source_sha256": "subnet/infra/capture.py",
        "workload_sha256": "subnet/infra/common.py",
        "weights_manifest_sha256": "evidence/vsr/model.sha256",
    }
    for key, path in pins.items():
        need(
            trace[key] == fingerprint((ROOT / path).read_bytes()),
            "Capture inputs differ from " + path,
        )
    need("A100" in trace["device"] and trace["peak_bytes"] > 0, "Wrong accelerator")
    for j, r in enumerate(trace["calibration"]):
        validate_row(r, 9100 + j)
    base = median8([r["end_us"] for r in trace["calibration"]])
    need(trace["deadline_us"] == 4 * base, "Deadline differs from calibration")
    runs = trace["runs"]
    need(len(runs) == 2 * RELEASES, "Missing release")
    pairs = {}
    for i, run in enumerate(runs):
        group = i // 2
        need(
            run["group"] == group and run["schedule"] == policy_order(group)[i % 2],
            "Run order changed",
        )
        rows = run["rows"]
        need(len(rows) == SIZE, "Missing requests")
        for offset, r in enumerate(rows):
            j = group * SIZE + offset
            validate_row(r, j)
            key = (r["input_sha256"], r["token_sha256"], r["tokens"], r["eos_seen"])
            need(
                pairs.setdefault(j, key) == key, "Compared workloads or outputs differ"
            )
        for a, b in zip(rows, rows[1:]):
            need(
                a["first_us"] < b["first_us"] and a["end_us"] < b["end_us"],
                "Unexpected scheduling order",
            )
            if run["schedule"] == "serial":
                need(a["end_us"] < b["first_us"], "Serial decode overlapped")
        if run["schedule"] == "round_robin":
            need(rows[-1]["first_us"] < rows[0]["end_us"], "Round-robin order mismatch")
    need(len(pairs) == SIZE * RELEASES, "Missing a paired observation")
    return base


def measurements(trace):
    deadline = trace["deadline_us"]
    return [
        dict(
            id=f"{run['schedule']}-{r['request']:02d}",
            schedule=run["schedule"],
            group=run["group"],
            deadline_us=deadline,
            archived=r["first_us"] <= deadline,
            **r,
        )
        for run in trace["runs"]
        for r in run["rows"]
    ]


def summarize(trace):
    base = validate(trace)
    rows = measurements(trace)

    def score(budget):
        values = {}
        for schedule in SCHEDULES:
            rs = [r for r in rows if r["schedule"] == schedule]
            counts = lambda key: [
                sum(r[key] <= budget for r in rs if r["group"] == g)
                for g in range(RELEASES)
            ]
            first = counts("first_us")
            complete = counts("end_us")
            values[schedule] = dict(
                n=len(rs),
                started=sum(first),
                completed=sum(complete),
                changed=sum(first) - sum(complete),
                started_by_release=first,
                completed_by_release=complete,
            )
        a, b = values.values()
        reversed_order = (a["started"] - b["started"]) * (
            a["completed"] - b["completed"]
        ) < 0
        opposite_bursts = sum(
            (i - j) * (k - l) < 0
            for i, j, k, l in zip(
                a["started_by_release"],
                b["started_by_release"],
                a["completed_by_release"],
                b["completed_by_release"],
                strict=True,
            )
        )
        return dict(
            deadline_us=budget,
            schedules=values,
            reversal=reversed_order,
            reversed_releases=opposite_bursts,
            differences=a["changed"] + b["changed"],
        )

    unlimited = score(max(r["end_us"] for r in rows))
    need(
        unlimited["differences"] == 0 and not unlimited["reversal"],
        "Negative control failed",
    )
    return dict(
        model=trace["model"],
        device=trace["device"],
        workload="controlled, fixed-length greedy decoding",
        paired_requests=SIZE * RELEASES,
        identical_token_streams=SIZE * RELEASES,
        prefixes_containing_eos=sum(r["eos_seen"] for r in rows),
        prefix_tokens=PREFIX,
        calibration_median_us=base,
        primary=score(4 * base),
        sensitivity={"3x": score(3 * base), "5x": score(5 * base)},
        all_complete=unlimited,
    )


@lru_cache(None)
def recorded():
    data = TRACE.read_bytes()
    need(fingerprint(data) == TRACE_SHA256, "Unknown timing trace")
    doc = json.loads(data)
    validate(doc)
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--trace", type=Path, help="An independent run from the same protocol"
    )
    parser.add_argument(
        "--check", type=Path, help="Require the same metrics as an existing report"
    )
    parser.add_argument("--out", type=Path, help="New JSON report file")
    args = parser.parse_args()
    trace = json.loads(args.trace.read_bytes()) if args.trace else recorded()
    result = summarize(trace)
    if args.check:
        need(
            result == json.loads(args.check.read_bytes()),
            "Report does not match the raw timing trace",
        )
    if args.out:
        with args.out.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
