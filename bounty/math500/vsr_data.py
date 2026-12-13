"""Pin, rebuild and verify the offline VSR / MATH-500 numeric slice.

Use only public output fields from an external archive. Do not generate answers,
select cases by their score or distribute the original reasoning traces.
"""

import argparse
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from bounty.protocol import ROOT, canonical

MATH_REPO = "HuggingFaceH4/MATH-500"
VSR_REPO = "YYYYYYibo/VSR-MATH500-Qwen2.5-7B-Rollouts"
MODEL = "Qwen/Qwen2.5-7B-Instruct"
SOURCES = {
    "math500.jsonl": {
        "repo": MATH_REPO,
        "revision": "6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be",
        "file": "test.jsonl",
        "sha256": "35dc41080a3680858b27fa7e0533d2d547825316fc5dafe5d316f4ccc5a06132",
    },
    "qwen.jsonl": {
        "repo": VSR_REPO,
        "revision": "5a3c3bff7c1aa0a0d9679ad1bd2f1a206d3e81de",
        "file": "math500_qwen25_7b_sources_8k.jsonl",
        "sha256": "3fadc901be9a47b63bd64a6652061e812b78303e0385baaffb6715e17663e50a",
    },
}
BUNDLE = ROOT / "benchmarks" / "vsr_math500.json.gz"


def source_url(key):
    item = SOURCES[key]
    return f"https://huggingface.co/datasets/{item['repo']}/resolve/{item['revision']}/{item['file']}"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def covered(raw):
    """Fixed shape filter. Does not read the original judgment."""
    if not isinstance(raw, str):
        return False
    value = re.sub(r"\\[dt]?frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", raw.strip())
    if not re.fullmatch(r"[+-]?[0-9]{1,12}(?:/[0-9]{1,12}|[.][0-9]{1,12})?", value):
        return False
    return "/" not in value or int(value.split("/")[1]) != 0


def read_source(path):
    if sha(path.read_bytes()) != SOURCES[path.name]["sha256"]:
        raise ValueError(f"Source digest mismatch for {path.name}")
    with path.open("rb") as stream:
        for line, raw in enumerate(stream, 1):
            yield line, sha(raw), json.loads(raw)


def build(folder):
    gold = [d for _, _, d in read_source(folder / "math500.jsonl")]
    if len(gold) != 500 or len({g["unique_id"] for g in gold}) != 500:
        raise ValueError("Expected 500 distinct MATH-500 questions")
    seen, counts, rows = set(), Counter(), []
    for line, fingerprint, r in read_source(folder / "qwen.jsonl"):
        idx, sample = r["dataset_index"], r["sample_index"]
        pair = (idx, sample)
        if pair in seen or idx not in range(500) or sample not in range(16):
            raise ValueError(f"Invalid or duplicate sample {pair}")
        seen.add(pair)
        target = gold[idx]
        if (
            r["dataset"],
            r["split"],
            r["model"],
            r["problem_id"],
            r["problem"],
            r["reference_answer_raw"],
        ) != (
            MATH_REPO,
            "test",
            MODEL,
            target["unique_id"],
            target["problem"],
            target["answer"],
        ):
            raise ValueError(f"Source alignment failed at line {line}")
        declared = r["is_correct_string_match"]
        if type(declared) is not bool or declared != (
            r["extracted_answer_normalized"] == r["reference_answer_normalized"]
        ):
            raise ValueError(f"Cannot reproduce string label at {line}")
        counts["archived_positive"] += declared
        counts["total"] += 1
        answer, ref = r["extracted_answer_raw"], target["answer"]
        if not covered(ref):
            counts["outside_reference"] += 1
            continue
        if not covered(answer):
            counts["outside_response"] += 1
            continue
        if (
            answer != r["extracted_answer_normalized"]
            or ref != r["reference_answer_normalized"]
            or r"\boxed{" + answer + "}" not in r["response_text"]
            or r["finish_reason"] != "stop"
        ):
            raise ValueError(
                f"Check extraction, termination and normalization at line {line}"
            )
        rows.append(
            {
                "id": f"M{idx:03}.{sample:02}",
                "problem_id": r["problem_id"],
                "line": line,
                "sha256": fingerprint,
                "answer": answer,
                "reference": ref,
                "archived": declared,
            }
        )
    if len(seen) != 8000:
        raise ValueError("Missing samples")
    counts["in_scope"] = len(rows)
    counts["problems"] = len(set(r["problem_id"] for r in rows))
    return {
        "model": MODEL,
        "sources": SOURCES,
        "filter": "simple-rational-v1",
        "counts": dict(counts),
        "rows": rows,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT / ".scratch/data")
    cli.add_argument(
        "--fetch",
        action="store_true",
        help="Download exact public source revisions if missing",
    )
    cli.add_argument(
        "--out",
        type=Path,
        help="Create a new compressed projection instead of comparing it",
    )
    args = cli.parse_args()
    if args.fetch:
        import subprocess

        args.data.mkdir(parents=True, exist_ok=True)
        for key in SOURCES:
            dest = args.data / key
            if not dest.exists():
                tmp = dest.with_suffix(".part")
                subprocess.run(
                    [
                        "curl",
                        "-fsSL",
                        "--retry",
                        "2",
                        "--max-time",
                        "300",
                        source_url(key),
                        "-o",
                        str(tmp),
                    ],
                    check=True,
                )
                if sha(tmp.read_bytes()) != SOURCES[key]["sha256"]:
                    raise ValueError(f"Unexpected upstream bytes for {key}")
                tmp.replace(dest)
    projection = build(args.data)
    blob = canonical(projection)
    if args.out:
        with args.out.open("xb") as out:
            out.write(gzip.compress(blob, mtime=0))
    elif gzip.decompress(BUNDLE.read_bytes()) != blob:
        raise ValueError("Local projection differs from pinned source data")
    print(
        json.dumps(
            {"verified": True, "counts": projection["counts"], "projection": sha(blob)},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
