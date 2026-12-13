"""Verify the public slice and the target-free Qwen3 run, then compare candidate selectors."""

import argparse
import hashlib
import json
from collections import Counter
from functools import lru_cache
from importlib.metadata import version
from pathlib import Path

from math_verify import parse, verify

from bounty.math500 import vsr
from bounty.math500.vsr_data import covered
from bounty.protocol import digest
from experiment.sample import last_box, sha
from experiment.selection import compare, form, styled

GOLD = "de429c73e3e86c7c373c1e27d468c88fc3a42490e0cba145901321ea55495a53"
PROMPTS = "7e30df1c78f658589028318392a907aefe9afc78a29cc2087dd87211c5daaf41"


def filehash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project(gold, generations):
    if filehash(gold) != GOLD:
        raise ValueError("Reference file differs from the prespecified sample")
    targets = json.loads(gold.read_bytes())
    observations = [json.loads(line) for line in generations.read_bytes().splitlines()]
    if len(targets) != 256 or len(observations) != 256:
        raise ValueError("Refusing to analyze a partial run")
    rows = []
    for t, o in zip(targets, observations, strict=True):
        if (
            o["index"] != t["index"]
            or t["sha256"] != o["sha256"]
            or o["model"] != "Qwen3-8B"
            or o["finish"] not in ("limit", "stop")
            or sha(o["response"]) != o["response_sha256"]
            or not covered(t["gold"])
            or not 0 <= o["tokens"] <= 1024
        ):
            raise ValueError("Prompt, model or answer integrity failure")
        answer = last_box(o["response"])
        status = (
            "limit"
            if o["finish"] == "limit"
            else "missing_box"
            if not answer
            else "unsupported"
            if not covered(answer)
            else "eligible"
        )
        rows.append(
            dict(
                id=f"H{t['index']:04d}",
                problem_id=t["index"],
                problem_sha256=t["sha256"],
                reference=t["gold"],
                status=status,
                finish=o["finish"],
                tokens=o["tokens"],
                answer=answer if status == "eligible" else None,
                response_sha256=o["response_sha256"],
            )
        )
    return dict(
        model="Qwen3-8B",
        prompts_sha256=PROMPTS,
        gold_sha256=GOLD,
        generations_sha256=filehash(generations),
        rows=rows,
    )


@lru_cache(None)
def symbolic(raw):
    value = parse("$" + raw + "$", fallback_mode="no_fallback")
    if not value:
        raise ValueError("No symbolic parse")
    return value


@lru_cache(None)
def judge(a, b):
    if not (covered(a) and covered(b)):
        raise ValueError("Unsupported scalar")
    exact = vsr.fraction_value(a) == vsr.fraction_value(b)
    left, right = vsr.product_ratio(a)
    ref, den = vsr.product_ratio(b)
    try:
        checked = bool(verify(symbolic(b), symbolic(a)))
    except (ValueError, TypeError, TimeoutError, ArithmeticError):
        checked = None
    return dict(
        lexical=a.strip() == b.strip(),
        styled=styled(a) == styled(b),
        exact=exact,
        patched=vsr.reduced(a) == vsr.reduced(b),
        cross=left * den == right * ref,
        symbolic=checked,
    )


def evaluate(data):
    rows = []
    status = Counter()
    disputed = []
    for r in data["rows"]:
        if r["status"] != "eligible":
            status[r["status"]] += 1
            continue
        result = judge(r["answer"], r["reference"])
        if not all(
            result[k] == result["exact"] for k in ("patched", "cross", "symbolic")
        ):
            disputed.append({**r, **result})
            status["disputed"] += 1
            continue
        if "archived" in r and r["archived"] != result["lexical"]:
            raise ValueError("Changed archive judgment")
        status["confirmed"] += 1
        rows.append({**r, **result})
    affected = [r for r in rows if not r["lexical"] and r["exact"]]
    return dict(
        model=data["model"],
        sample_sha256=digest(data),
        math_verify=version("math-verify"),
        input_count=len(data["rows"]),
        status=dict(status),
        disputes=disputed,
        decisions_sha256=digest(rows),
        denominator=len(rows),
        score={
            k: sum(r[k] for r in rows)
            for k in ("lexical", "styled", "exact", "patched", "cross", "symbolic")
        },
        newly_accepted=len(affected),
        newly_rejected=sum(r["lexical"] and not r["exact"] for r in rows),
        affected_problems=len({r["problem_id"] for r in affected}),
        categories=dict(Counter(form(r) for r in affected)),
        changes=[r["id"] for r in affected],
        comparison=compare(rows),
    )


def development():
    return dict(
        model=vsr.archive()["model"],
        projection=vsr.PROJECTION,
        rows=[dict(r, status="eligible") for r in vsr.archive()["rows"]],
    )


def verify_projection(data):
    if (
        data["gold_sha256"] != GOLD
        or data["prompts_sha256"] != PROMPTS
        or data["model"] != "Qwen3-8B"
        or len(data["rows"]) != 256
        or len({r["problem_id"] for r in data["rows"]}) != 256
    ):
        raise ValueError("Invalid holdout manifest")
    for row in data["rows"]:
        if (
            row["status"] not in ("eligible", "limit", "missing_box", "unsupported")
            or (row["status"] == "eligible") != covered(row["answer"])
            or (row["status"] == "limit") != (row["finish"] == "limit")
            or not covered(row["reference"])
        ):
            raise ValueError("Inconsistent final-answer projection")
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--archive", action="store_true")
    choice.add_argument("--generations", type=Path)
    choice.add_argument("--projection", type=Path)
    p.add_argument("--gold", type=Path)
    p.add_argument("--save-projection", type=Path)
    p.add_argument("--check", type=Path)
    args = p.parse_args()
    if args.archive:
        data = development()
    elif args.generations:
        if not args.gold or not args.save_projection:
            p.error("Supply --gold and --save-projection")
        data = verify_projection(project(args.gold, args.generations))
        with args.save_projection.open("x") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    else:
        data = verify_projection(json.loads(args.projection.read_bytes()))
    output = evaluate(data)
    if args.check:
        if output != json.loads(args.check.read_bytes()):
            raise ValueError("Results differ from the published experiment")
        print(
            "MATCH",
            output["model"],
            output["denominator"],
            output["newly_accepted"],
            output["decisions_sha256"],
        )
    else:
        print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
