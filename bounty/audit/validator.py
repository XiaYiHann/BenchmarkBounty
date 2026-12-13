"""Deterministic reference, independent hand labels and Math-Verify cross-check."""

import json
import re
import subprocess
import sys
from fractions import Fraction
from functools import lru_cache

from bounty.math500 import vsr
from bounty.protocol import ROOT, digest

ROOT_CAUSE = "literal-string-1/equivalent-rational"


def number(s):
    if not isinstance(s, str) or not re.fullmatch(
        r"[+-]?[0-9]{1,12}(?:/[0-9]{1,12}|[.][0-9]{1,12})?", s
    ):
        raise ValueError("Expected integer, finite decimal or fraction")
    try:
        return Fraction(s)
    except ZeroDivisionError as exc:
        raise ValueError("Zero denominator") from exc


def evaluate(spec, version):
    if vsr.real(spec):
        return vsr.inspect(spec, version)
    rows = {}
    for q in spec["items"]:
        for model in ("A", "B"):
            text, ref = q[model], q["gold"]
            exact = number(text) == number(ref)
            if exact != q["labels"][model]:
                raise ValueError("人工真值与精确运算不一致，暂停裁决。")
            accepted = (
                text == ref if spec[version]["grader"] == "literal-string-1" else exact
            )
            rows[q["id"] + model] = dict(
                model=model,
                question=q["id"],
                answer=text,
                reference=ref,
                accepted=accepted,
                expected=exact,
                mismatch=exact != accepted,
            )
    return rows


@lru_cache(maxsize=1)
def math_verify():
    # Parse in a main-thread subprocess so the parser's signal timers are usable.
    raw = subprocess.check_output(
        [sys.executable, str(ROOT / "evidence/replay.py")], timeout=25
    )
    return json.loads(raw)


def check_external(spec):
    if vsr.real(spec):
        return vsr.external(spec)
    result = math_verify()
    cases = result["synthetic"]
    for i, q in enumerate(spec["items"]):
        for model in ("A", "B"):
            row = cases[model][i]
            expected = "accepted" if q["labels"][model] else "rejected"
            if (row["answer"], row["gold"], row["math_verify"]) != (
                q[model],
                q["gold"],
                expected,
            ):
                raise ValueError("Math-Verify 与固定样本不一致，暂停结算。")
    return {
        "library": "Math-Verify",
        "version": result["math_verify_version"],
        "matches": 6,
        "evidence": digest(cases),
    }
