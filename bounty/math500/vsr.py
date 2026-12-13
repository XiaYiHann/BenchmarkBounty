"""Read-only adapter for a fixed projection of VSR's public MATH-500 outputs."""

import gzip
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from importlib.metadata import version as installed
from math import gcd

from bounty.math500.vsr_data import BUNDLE, MODEL, SOURCES, sha
from bounty.protocol import ROOT, digest

DATASET = "vsr-math500-rational-v1"
PROJECTION = "f7ddc12bcf5531f4f2ceb22be7facffb43249d6dbc8e8fcf0d29b66020a488be"
CAUSE = "vsr/normalized-string-vs-exact-rational"
FEATURED = "M266.00"
DUPLICATE = "M162.00"
NEGATIVE = "M326.05"


@lru_cache(maxsize=1)
def archive():
    raw = gzip.decompress(BUNDLE.read_bytes())
    if sha(raw) != PROJECTION:
        raise ValueError("MATH-500 回放数据校验失败，请从固定版本重新构建。")
    data = json.loads(raw)
    if data["sources"] != SOURCES or data["model"] != MODEL:
        raise ValueError("档案来源不符。")
    return data


def contract():
    return {
        "dataset": DATASET,
        "projection_sha256": PROJECTION,
        "sources": SOURCES,
        "model": MODEL,
        "counts": archive()["counts"],
        "policy": "Exact rational equivalence on final answers only. No rounding. One numeric-equivalence finding per order.",
        "v1": {"version": "v1", "grader": "VSR/is_correct_string_match"},
        "v2": {"version": "v2", "grader": "local/reduced-ratio-v1"},
    }


def real(spec):
    return spec.get("dataset") == DATASET


def scope(spec):
    if spec.get("projection_sha256") != PROJECTION:
        raise ValueError("未知的档案快照。")
    return archive()["rows"]


def fraction_value(s):
    """Validator: exact rational, no float or approximate equality."""
    literal = re.sub(r"\\[dt]?frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", s.strip())
    return Fraction(literal)


def reduced(s):
    """Local patch: canonicalize simple decimal and fraction forms with integer GCD."""
    text = s.strip()
    if "frac" in text:
        p, q = map(int, re.findall(r"\{(-?\d+)\}", text))
        if text.startswith("-"):
            p = -p
    elif "/" in text:
        p, q = map(int, text.split("/"))
    elif "." in text:
        digits, decimals = text.split(".")
        p, q = int(digits + decimals), 10 ** len(decimals)
    else:
        p, q = int(text), 1
    if q <= 0:
        raise ValueError("Invalid denominator")
    factor = gcd(p, q)
    return p // factor, q // factor


def product_ratio(s):
    """First audit path, independently interpret the two operands."""
    text = s.strip().replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    if "\\frac" in text:
        sign, parts = text.split("\\frac")
        numerator, denominator = parts.strip("{}").split("}{")
        return int(sign + numerator), int(denominator)
    if "/" in text:
        numerator, denominator = text.split("/")
        return int(numerator), int(denominator)
    return Decimal(text).as_integer_ratio()


def cross_check(rows):
    decision = {}
    for row in rows:
        a, b = product_ratio(row["answer"])
        c, d = product_ratio(row["reference"])
        decision[row["id"]] = a * d == b * c
    return decision


def inspect(spec, version, *, fresh=False):
    if version not in ("v1", "v2"):
        raise ValueError("Unknown audit version")
    scope(spec)
    return _compute(version) if fresh else _inspect(version)


@lru_cache(maxsize=2)
def _inspect(version):
    return _compute(version)


def _compute(version):
    evidence = {}
    for item in archive()["rows"]:
        value, ref = item["answer"], item["reference"]
        if item["archived"] != (value == ref):
            raise ValueError("原始标签无法由档案字段复现。")
        accepted = (
            item["archived"] if version == "v1" else reduced(value) == reduced(ref)
        )
        expected = fraction_value(value) == fraction_value(ref)
        evidence[item["id"]] = {
            **item,
            "accepted": accepted,
            "expected": expected,
            "mismatch": accepted != expected,
        }
    return evidence


def symbolic():
    """Math-Verify is only applied to the pinned scalar projection."""
    from math_verify import parse, verify

    @lru_cache(None)
    def parsed(raw):
        value = parse("$" + raw + "$", fallback_mode="no_fallback")
        if not value:
            raise ValueError("无法复验数值。")
        return value

    @lru_cache(None)
    def match(gold, answer):
        return bool(verify(parsed(gold), parsed(answer)))

    labels = {r["id"]: match(r["reference"], r["answer"]) for r in archive()["rows"]}
    return {
        "version": installed("math-verify"),
        "labels": labels,
        "distinct_pairs": match.cache_info().currsize,
    }


@lru_cache(maxsize=1)
def math_result():
    data = subprocess.check_output(
        [sys.executable, "-m", "bounty.math500.vsr"], cwd=ROOT, timeout=60
    )
    return json.loads(data)


def external(spec):
    expected = {k: r["expected"] for k, r in inspect(spec, "v1").items()}
    result = math_result()
    if expected != result["labels"]:
        raise ValueError("Math-Verify 与精确判定有分歧，冻结结算。")
    return {
        "library": "Math-Verify",
        "version": result["version"],
        "matches": len(expected),
        "distinct_pairs": result["distinct_pairs"],
        "evidence": digest(expected),
    }


def class_of(row):
    if "." in row["answer"] or "." in row["reference"]:
        return "decimal_fraction"
    if product_ratio(row["answer"]) == product_ratio(row["reference"]):
        return "latex_style"
    return "unreduced_fraction"


def summary(spec):
    rows = inspect(spec, "v1")
    revised = inspect(spec, "v2")
    affected = defaultdict(list)
    counts = Counter()
    for r in rows.values():
        if r["mismatch"]:
            affected[r["problem_id"]].append(r["id"])
            counts[class_of(r)] += 1
    return dict(
        **archive()["counts"],
        original=sum(r["accepted"] for r in rows.values()),
        corrected=sum(r["accepted"] for r in revised.values()),
        false_negative=sum(not r["accepted"] and r["expected"] for r in rows.values()),
        false_positive=sum(r["accepted"] and not r["expected"] for r in rows.values()),
        affected=dict(affected),
        by_form=dict(counts),
    )


def main():
    print(json.dumps(symbolic()))


def differences_csv(spec):
    import csv
    import io

    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(
        [
            "record_id",
            "problem_id",
            "source_line",
            "raw_answer",
            "reference",
            "archived",
            "exact",
            "local_v2",
            "form",
            "source_line_sha256",
        ]
    )
    v2 = inspect(spec, "v2")
    for key, r in inspect(spec, "v1").items():
        if r["mismatch"]:
            writer.writerow(
                [
                    key,
                    r["problem_id"],
                    r["line"],
                    r["answer"],
                    r["reference"],
                    int(r["archived"]),
                    int(r["expected"]),
                    int(v2[key]["accepted"]),
                    class_of(r),
                    r["sha256"],
                ]
            )
    return stream.getvalue()


if __name__ == "__main__":
    main()
