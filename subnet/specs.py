"""Safe, deterministic, JSON-declarative AuditSpec SDK for BenchmarkBounty.

Allows benchmark maintainers to define and audit custom benchmark contracts
without executing arbitrary untrusted code. No eval(), exec(), dynamic imports,
or user-supplied regular expressions are permitted.
"""

from __future__ import annotations

import json
import math
import random
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import Any

from bounty.protocol import canonical, digest

SCHEMA = "benchmark-bounty-spec/1"
MAX_SPEC_BYTES = 64 * 1024
MAX_RECORDS = 512
MAX_ROOTS = 16
MAX_RULE_DEPTH = 8
MAX_RULES_PER_COMBINATOR = 16
MAX_STRING_LEN = 4096
SPEC_TASK_PREFIX = "spec:"
LIMIT = 3

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,47}$")
_IDENT_RE = re.compile(r"^[a-z][a-z0-9_]{1,31}$")
_RECORD_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
_SPEC_TASK_RE = re.compile(r"^spec:([a-z0-9][a-z0-9-]{1,47})@([0-9a-f]{64})$")
_CODE_FENCE_RE = re.compile(r"^\s*```(?:json)?\s*\n(.*?)\n\s*```\s*$", re.DOTALL)

_TOP_KEYS = {
    "schema",
    "id",
    "title",
    "version",
    "capability",
    "oracle",
    "source",
    "synthetic",
    "methods",
    "strategies",
    "roots",
    "rule",
    "root_rules",
    "signals",
    "records",
    "spec_digest",
}
_OPTIONAL_TOP_KEYS = {"v2_rule"}
_CAPABILITY_KEYS = {"domain", "test"}
_OPTIONAL_CAPABILITY_KEYS = {"prefix_tokens", "deadline_us"}
_RECORD_KEYS = {"id", "archived", "input"}
_ROOT_RULE_KEYS = {"root", "when"}
_THRESHOLD_OPS = ("<=", "<", ">=", ">", "==", "!=")
_STRING_OPS = (
    "equals",
    "equals_stripped",
    "starts_with",
    "ends_with",
    "contains",
    "raw_json_eq",
)
_JSON_HINT_KINDS = ("reordered_tokens", "whitespace_only", "numeric_notation")
_EXPR_OPS = ("add", "sub", "max", "min")
_DIFF_METRICS = ("abs_len_diff", "whitespace_delta", "raw_len_left")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_real(value: Any) -> bool:
    if type(value) is int:
        return True
    if type(value) is float:
        return math.isfinite(value)
    return False


def _is_nonempty_str(value: Any, max_len: int = MAX_STRING_LEN) -> bool:
    return isinstance(value, str) and 1 <= len(value.strip()) and len(value) <= max_len


def _check_keys(
    obj: Any, required: set[str], optional: set[str] | None, label: str
) -> None:
    _require(isinstance(obj, dict), f"{label} must be a JSON object")
    opt = optional or set()
    keys = set(obj)
    missing = required - keys
    unknown = keys - required - opt
    _require(not missing, f"{label} missing required fields: {sorted(missing)}")
    _require(not unknown, f"{label} has unknown fields: {sorted(unknown)}")


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON object key: {k!r}")
        out[k] = v
    return out


def _reject_constant(token: str) -> Any:
    raise ValueError(f"Non-standard JSON numeric constant rejected: {token}")


def _check_json_finite(value: Any, label: str, depth: int = 0) -> None:
    _require(depth <= 24, f"{label} exceeds maximum JSON nesting depth")
    if value is None or type(value) is bool or type(value) is int or type(value) is str:
        return
    if type(value) is float:
        _require(math.isfinite(value), f"{label} contains non-finite float")
        return
    if isinstance(value, list):
        for item in value:
            _check_json_finite(item, label, depth + 1)
        return
    if isinstance(value, dict):
        for k, v in value.items():
            _require(isinstance(k, str), f"{label} contains non-string object key")
            _check_json_finite(v, label, depth + 1)
        return
    raise ValueError(f"{label} contains unsupported JSON type: {type(value).__name__}")


def is_spec_task(task: Any) -> bool:
    return isinstance(task, str) and task.startswith(SPEC_TASK_PREFIX)


def compute_spec_digest(raw: dict[str, Any]) -> str:
    """Compute canonical SHA-256 digest over a spec object excluding spec_digest."""
    _require(isinstance(raw, dict), "Audit spec must be a JSON object")
    payload = {k: v for k, v in raw.items() if k != "spec_digest"}
    _check_json_finite(payload, "audit_spec")
    return digest(payload)


def seal_spec(raw: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of raw stamped with its canonical spec_digest."""
    payload = {k: v for k, v in raw.items() if k != "spec_digest"}
    stamped = {**payload, "spec_digest": compute_spec_digest(payload)}
    validate_spec(stamped)
    return stamped


# ---------------------------------------------------------------------------
# Numeric expression & rule validation
# ---------------------------------------------------------------------------


def _validate_num_expr(expr: Any, label: str, depth: int = 0) -> None:
    _require(depth <= MAX_RULE_DEPTH, f"{label} exceeds max expression depth")
    if isinstance(expr, str):
        _require(_is_nonempty_str(expr, 128), f"{label} field name invalid")
        return
    _require(isinstance(expr, dict) and len(expr) == 1, f"{label} invalid numeric expr")
    op, val = next(iter(expr.items()))
    if op == "const":
        _require(_is_real(val), f"{label}.const must be a finite number")
        return
    _require(op in _EXPR_OPS, f"{label} unknown numeric operator: {op!r}")
    _require(
        isinstance(val, list) and len(val) == 2,
        f"{label}.{op} must be a 2-element list",
    )
    _validate_num_expr(val[0], f"{label}.{op}[0]", depth + 1)
    _validate_num_expr(val[1], f"{label}.{op}[1]", depth + 1)


def _validate_rule(rule: Any, label: str = "rule", depth: int = 0) -> None:
    _require(depth <= MAX_RULE_DEPTH, f"{label} exceeds maximum rule depth")
    _require(isinstance(rule, dict), f"{label} must be a JSON object")
    kind = rule.get("type")
    _require(isinstance(kind, str), f"{label}.type must be a string")

    if kind == "json_equiv":
        _check_keys(
            rule,
            {"type", "actual", "expected"},
            {
                "ignore_key_order",
                "ignore_whitespace",
                "numeric_int_float_equiv",
                "numeric_tolerance",
                "strip_code_fences",
                "ignore_fields",
                "require_valid_json",
            },
            label,
        )
        _require(_is_nonempty_str(rule["actual"], 128), f"{label}.actual invalid")
        _require(_is_nonempty_str(rule["expected"], 128), f"{label}.expected invalid")
        for flag in (
            "ignore_key_order",
            "ignore_whitespace",
            "numeric_int_float_equiv",
            "strip_code_fences",
            "require_valid_json",
        ):
            if flag in rule:
                _require(type(rule[flag]) is bool, f"{label}.{flag} must be a bool")
        if "numeric_tolerance" in rule:
            tol = rule["numeric_tolerance"]
            _require(
                _is_real(tol) and tol >= 0,
                f"{label}.numeric_tolerance must be a non-negative finite number",
            )
        if "ignore_fields" in rule:
            fields = rule["ignore_fields"]
            _require(
                isinstance(fields, list)
                and all(_is_nonempty_str(f, 128) for f in fields),
                f"{label}.ignore_fields must be a list of strings",
            )
        return

    if kind == "threshold_cmp":
        _check_keys(rule, {"type", "left", "op", "right"}, None, label)
        _require(rule["op"] in _THRESHOLD_OPS, f"{label}.op unsupported: {rule['op']!r}")
        _validate_num_expr(rule["left"], f"{label}.left", depth + 1)
        _validate_num_expr(rule["right"], f"{label}.right", depth + 1)
        return

    if kind == "field_eq":
        _check_keys(
            rule,
            {"type", "left"},
            {"right", "value", "strip_whitespace", "case_insensitive", "strict_type"},
            label,
        )
        _require(_is_nonempty_str(rule["left"], 128), f"{label}.left invalid")
        _require(
            ("right" in rule) ^ ("value" in rule),
            f"{label} must specify exactly one of 'right' or 'value'",
        )
        if "right" in rule:
            _require(_is_nonempty_str(rule["right"], 128), f"{label}.right invalid")
        for flag in ("strip_whitespace", "case_insensitive", "strict_type"):
            if flag in rule:
                _require(type(rule[flag]) is bool, f"{label}.{flag} must be a bool")
        return

    if kind == "set_overlap":
        _check_keys(
            rule,
            {"type", "actual", "expected"},
            {"top_k", "min_hits", "distinct", "exact_match"},
            label,
        )
        _require(_is_nonempty_str(rule["actual"], 128), f"{label}.actual invalid")
        _require(_is_nonempty_str(rule["expected"], 128), f"{label}.expected invalid")
        if "top_k" in rule and rule["top_k"] is not None:
            _require(
                _is_int(rule["top_k"]) and rule["top_k"] >= 1,
                f"{label}.top_k must be a positive int",
            )
        if "min_hits" in rule:
            _require(
                _is_int(rule["min_hits"]) and rule["min_hits"] >= 0,
                f"{label}.min_hits must be a non-negative int",
            )
        for flag in ("distinct", "exact_match"):
            if flag in rule:
                _require(type(rule[flag]) is bool, f"{label}.{flag} must be a bool")
        return

    if kind == "string_rule":
        _check_keys(
            rule,
            {"type", "actual", "op"},
            {"expected", "value"},
            label,
        )
        _require(_is_nonempty_str(rule["actual"], 128), f"{label}.actual invalid")
        _require(rule["op"] in _STRING_OPS, f"{label}.op unsupported: {rule['op']!r}")
        _require(
            ("expected" in rule) ^ ("value" in rule),
            f"{label} must specify exactly one of 'expected' or 'value'",
        )
        if "expected" in rule:
            _require(_is_nonempty_str(rule["expected"], 128), f"{label}.expected invalid")
        if "value" in rule:
            _require(isinstance(rule["value"], str), f"{label}.value must be a string")
        return

    if kind == "json_hint":
        _check_keys(rule, {"type", "actual", "expected", "kind"}, None, label)
        _require(_is_nonempty_str(rule["actual"], 128), f"{label}.actual invalid")
        _require(_is_nonempty_str(rule["expected"], 128), f"{label}.expected invalid")
        _require(
            rule["kind"] in _JSON_HINT_KINDS,
            f"{label}.kind unsupported: {rule['kind']!r}",
        )
        return

    if kind in ("all", "any"):
        _check_keys(rule, {"type", "rules"}, None, label)
        items = rule["rules"]
        _require(
            isinstance(items, list) and 1 <= len(items) <= MAX_RULES_PER_COMBINATOR,
            f"{label}.rules must contain 1 to {MAX_RULES_PER_COMBINATOR} rules",
        )
        for i, sub in enumerate(items):
            _validate_rule(sub, f"{label}.rules[{i}]", depth + 1)
        return

    if kind == "not":
        _check_keys(rule, {"type", "rule"}, None, label)
        _validate_rule(rule["rule"], f"{label}.rule", depth + 1)
        return

    raise ValueError(f"Unknown rule type: {kind!r}")


def _validate_signal(sig: Any, label: str) -> None:
    _check_keys(sig, {"type"}, {"filter_archived", "expr", "rule", "left", "right", "metric", "buckets", "terms"}, label)
    if "filter_archived" in sig and sig["filter_archived"] is not None:
        _require(
            type(sig["filter_archived"]) is bool,
            f"{label}.filter_archived must be bool or null",
        )
    kind = sig["type"]
    if kind == "numeric_field":
        _check_keys(sig, {"type", "expr"}, {"filter_archived"}, label)
        _validate_num_expr(sig["expr"], f"{label}.expr")
        return
    if kind == "boolean_rule":
        _check_keys(sig, {"type", "rule"}, {"filter_archived"}, label)
        _validate_rule(sig["rule"], f"{label}.rule")
        return
    if kind == "string_diff_metric":
        _check_keys(sig, {"type", "left", "right", "metric"}, {"filter_archived"}, label)
        _require(_is_nonempty_str(sig["left"], 128), f"{label}.left invalid")
        _require(_is_nonempty_str(sig["right"], 128), f"{label}.right invalid")
        _require(sig["metric"] in _DIFF_METRICS, f"{label}.metric unsupported")
        return
    if kind == "diversity_buckets":
        _check_keys(sig, {"type", "buckets"}, {"filter_archived"}, label)
        buckets = sig["buckets"]
        _require(
            isinstance(buckets, list) and 1 <= len(buckets) <= LIMIT,
            f"{label}.buckets must contain 1 to {LIMIT} rules",
        )
        for i, b in enumerate(buckets):
            _validate_rule(b, f"{label}.buckets[{i}]")
        return
    if kind == "weighted_sum":
        _check_keys(sig, {"type", "terms"}, {"filter_archived"}, label)
        terms = sig["terms"]
        _require(
            isinstance(terms, list) and 1 <= len(terms) <= 8,
            f"{label}.terms must contain 1 to 8 entries",
        )
        for i, term in enumerate(terms):
            _check_keys(term, {"weight", "rule"}, None, f"{label}.terms[{i}]")
            _require(_is_real(term["weight"]), f"{label}.terms[{i}].weight invalid")
            _validate_rule(term["rule"], f"{label}.terms[{i}].rule")
        return
    raise ValueError(f"Unknown signal type: {kind!r}")


# ---------------------------------------------------------------------------
# Safe deterministic rule evaluation (3 distinct paths for JSON & arithmetic)
# ---------------------------------------------------------------------------


def _parse_json_candidate(
    value: Any, *, strip_fences: bool = False
) -> tuple[bool, Any]:
    if isinstance(value, str):
        text = value
        if strip_fences:
            match = _CODE_FENCE_RE.match(text)
            if match:
                text = match.group(1)
        try:
            parsed = json.loads(
                text,
                object_pairs_hook=_no_duplicate_keys,
                parse_constant=_reject_constant,
            )
            _check_json_finite(parsed, "json_value")
            return True, parsed
        except (ValueError, TypeError):
            return False, None
    try:
        _check_json_finite(value, "json_value")
        return True, value
    except ValueError:
        return False, None


def _strip_ignored(value: Any, ignore_fields: frozenset[str]) -> Any:
    if ignore_fields and isinstance(value, dict):
        return {k: v for k, v in value.items() if k not in ignore_fields}
    return value


def _raw_ws_stripped(text: str) -> str:
    """Strip whitespace outside JSON string literals."""
    out: list[str] = []
    in_str = False
    escape = False
    for ch in text:
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
                out.append(ch)
            elif not ch.isspace():
                out.append(ch)
    return "".join(out)


def _canonicalize_json_value(
    value: Any,
    *,
    ignore_key_order: bool,
    numeric_int_float_equiv: bool,
) -> Any:
    if value is None or type(value) is bool or type(value) is str:
        return {"t": type(value).__name__, "v": value}
    if type(value) is int or type(value) is float:
        if type(value) is float and value == 0:
            value = 0.0
        if numeric_int_float_equiv:
            num = float(value) if type(value) is float else value
            # Normalize integer-valued floats to int tag for canonical equality.
            if type(num) is float and num.is_integer():
                return {"t": "num", "v": int(num)}
            return {"t": "num", "v": num}
        return {"t": type(value).__name__, "v": value}
    if isinstance(value, list):
        return [
            _canonicalize_json_value(
                item,
                ignore_key_order=ignore_key_order,
                numeric_int_float_equiv=numeric_int_float_equiv,
            )
            for item in value
        ]
    if isinstance(value, dict):
        items = [
            (
                k,
                _canonicalize_json_value(
                    v,
                    ignore_key_order=ignore_key_order,
                    numeric_int_float_equiv=numeric_int_float_equiv,
                ),
            )
            for k, v in value.items()
        ]
        if ignore_key_order:
            items.sort(key=lambda kv: kv[0])
        return {"t": "obj", "items": items}
    return {"t": "other", "v": value}


def _to_fraction(value: int | float) -> Fraction:
    return Fraction(value) if type(value) is int else Fraction(str(value))


def _flatten_json_leaves(
    value: Any,
    *,
    ignore_key_order: bool,
    path: tuple[Any, ...] = (),
) -> list[tuple[tuple[Any, ...], str, Any]]:
    """Engine A helper: flatten a JSON tree into ordered (path, tag, value) leaves."""
    if value is None:
        return [(path, "none", None)]
    if type(value) is bool:
        return [(path, "bool", value)]
    if type(value) is int:
        return [(path, "int", value)]
    if type(value) is float:
        return [(path, "float", 0.0 if value == 0 else value)]
    if type(value) is str:
        return [(path, "str", value)]
    if isinstance(value, list):
        if not value:
            return [(path, "empty_list", ())]
        leaves: list[tuple[tuple[Any, ...], str, Any]] = []
        for idx, item in enumerate(value):
            leaves.extend(
                _flatten_json_leaves(
                    item, ignore_key_order=ignore_key_order, path=(*path, ("i", idx))
                )
            )
        return leaves
    if isinstance(value, dict):
        if not value:
            return [(path, "empty_dict", ())]
        keys = sorted(value.keys()) if ignore_key_order else list(value.keys())
        leaves = []
        for k in keys:
            leaves.extend(
                _flatten_json_leaves(
                    value[k], ignore_key_order=ignore_key_order, path=(*path, ("k", k))
                )
            )
        return leaves
    return [(path, type(value).__name__, value)]


def _json_leaf_tol_eq(
    a: Any,
    b: Any,
    *,
    ignore_key_order: bool,
    int_float: bool,
    tol_frac: Fraction,
) -> bool:
    """Engine A tolerant comparison over flattened path/leaf streams with exact Fraction."""
    la = _flatten_json_leaves(a, ignore_key_order=ignore_key_order)
    lb = _flatten_json_leaves(b, ignore_key_order=ignore_key_order)
    if len(la) != len(lb):
        return False
    for (pa, ta, va), (pb, tb, vb) in zip(la, lb, strict=True):
        if pa != pb:
            return False
        if ta in ("int", "float") and tb in ("int", "float"):
            if not int_float and ta != tb:
                return False
            if abs(_to_fraction(va) - _to_fraction(vb)) > tol_frac:
                return False
        elif ta != tb or va != vb:
            return False
    return True


def _json_equiv_canonical(rule: dict[str, Any], inp: dict[str, Any]) -> bool:
    """Engine A: canonical JSON serialization / flattened leaf-stream comparison."""
    if rule["actual"] not in inp or rule["expected"] not in inp:
        return False
    raw_a = inp[rule["actual"]]
    raw_b = inp[rule["expected"]]
    strip_fences = rule.get("strip_code_fences", False)
    ignore_key_order = rule.get("ignore_key_order", True)
    ignore_whitespace = rule.get("ignore_whitespace", True)
    int_float = rule.get("numeric_int_float_equiv", True)
    tol = rule.get("numeric_tolerance", 0.0)
    tol_frac = _to_fraction(tol)
    ignore_fields = frozenset(rule.get("ignore_fields", ()))
    require_valid = rule.get("require_valid_json", True)

    if isinstance(raw_a, str) and strip_fences:
        m = _CODE_FENCE_RE.match(raw_a)
        if m:
            raw_a = m.group(1)
    if isinstance(raw_b, str) and strip_fences:
        m = _CODE_FENCE_RE.match(raw_b)
        if m:
            raw_b = m.group(1)

    ok_a, val_a = _parse_json_candidate(raw_a)
    ok_b, val_b = _parse_json_candidate(raw_b)
    if not (ok_a and ok_b):
        if require_valid:
            return False
        return raw_a == raw_b

    # Strict whitespace check applies whenever raw string formatting is significant.
    if (
        not ignore_whitespace
        and isinstance(raw_a, str)
        and isinstance(raw_b, str)
        and not ignore_fields
    ):
        if ignore_key_order:
            if _raw_ws_style(raw_a) != _raw_ws_style(raw_b):
                return False
        elif not int_float and tol_frac == 0:
            return raw_a == raw_b
        elif _raw_ws_style(raw_a) != _raw_ws_style(raw_b):
            return False

    if not ignore_key_order and not _key_order_matches(val_a, val_b, ignore_fields):
        return False

    val_a = _strip_ignored(val_a, ignore_fields)
    val_b = _strip_ignored(val_b, ignore_fields)
    if tol_frac > 0:
        return _json_leaf_tol_eq(
            val_a,
            val_b,
            ignore_key_order=ignore_key_order,
            int_float=int_float,
            tol_frac=tol_frac,
        )
    norm_a = _canonicalize_json_value(
        val_a, ignore_key_order=ignore_key_order, numeric_int_float_equiv=int_float
    )
    norm_b = _canonicalize_json_value(
        val_b, ignore_key_order=ignore_key_order, numeric_int_float_equiv=int_float
    )
    return canonical(norm_a) == canonical(norm_b)


def _raw_ws_style(text: str) -> dict[str, list[str]]:
    """Capture formatting whitespace before and after JSON punctuation outside strings."""
    buckets: dict[str, set[str]] = {}
    in_str = False
    escape = False
    i = 0
    n = len(text)
    pending_ws = ""
    saw_token = False
    while i < n:
        ch = text[i]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            pending_ws = ""
            i += 1
            continue
        if ch == '"':
            if not saw_token and pending_ws:
                buckets.setdefault("^", set()).add(pending_ws)
            saw_token = True
            in_str = True
            pending_ws = ""
            i += 1
            continue
        if ch.isspace():
            j = i + 1
            while j < n and text[j].isspace():
                j += 1
            pending_ws = text[i:j]
            i = j
            continue
        if ch in "{}[],:":
            if not saw_token and pending_ws:
                buckets.setdefault("^", set()).add(pending_ws)
            saw_token = True
            buckets.setdefault(f"<{ch}", set()).add(pending_ws)
            j = i + 1
            while j < n and text[j].isspace():
                j += 1
            after = text[i + 1 : j]
            buckets.setdefault(f">{ch}", set()).add(after)
            pending_ws = after
            i = j
            continue
        if not saw_token and pending_ws:
            buckets.setdefault("^", set()).add(pending_ws)
        saw_token = True
        pending_ws = ""
        i += 1
    if pending_ws:
        buckets.setdefault("$", set()).add(pending_ws)
    return {k: sorted(v) for k, v in sorted(buckets.items())}


def _key_order_matches(a: Any, b: Any, ignore_fields: frozenset[str] = frozenset()) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        ka = [k for k in a.keys() if k not in ignore_fields]
        kb = [k for k in b.keys() if k not in ignore_fields]
        if ka != kb:
            return False
        return all(_key_order_matches(a[k], b[k]) for k in ka)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(
            _key_order_matches(x, y) for x, y in zip(a, b, strict=True)
        )
    return True


def _json_structural_eq(
    a: Any,
    b: Any,
    *,
    ignore_key_order: bool,
    int_float: bool,
    tol_frac: Fraction,
) -> bool:
    """Engine B: recursive structural comparator using exact Fraction arithmetic."""
    if a is None or b is None:
        return a is b
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a is b
    if (type(a) is int or type(a) is float) and (type(b) is int or type(b) is float):
        if not int_float and type(a) is not type(b):
            return False
        fa = _to_fraction(a)
        fb = _to_fraction(b)
        if tol_frac > 0:
            return abs(fa - fb) <= tol_frac
        return fa == fb
    if type(a) is str and type(b) is str:
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(
            _json_structural_eq(
                x, y, ignore_key_order=ignore_key_order, int_float=int_float, tol_frac=tol_frac
            )
            for x, y in zip(a, b, strict=True)
        )
    if isinstance(a, dict) and isinstance(b, dict):
        if ignore_key_order:
            if set(a.keys()) != set(b.keys()):
                return False
        else:
            if list(a.keys()) != list(b.keys()):
                return False
        return all(
            _json_structural_eq(
                a[k],
                b[k],
                ignore_key_order=ignore_key_order,
                int_float=int_float,
                tol_frac=tol_frac,
            )
            for k in a.keys()
        )
    return False


def _decimal_within_tol(da: Decimal, db: Decimal, tol_dec: Decimal) -> bool:
    """Exact Decimal |da - db| <= tol_dec without fixed 28-digit truncation."""
    from decimal import localcontext

    if da.compare(db) == 0:
        return True
    digits_a = len(da.as_tuple().digits)
    digits_b = len(db.as_tuple().digits)
    span = abs(da.adjusted() - db.adjusted())
    needed = max(64, digits_a + digits_b + span + 8)
    with localcontext() as ctx:
        ctx.prec = needed
        return abs(da - db) <= tol_dec


def _json_decimal_eq(
    a: Any,
    b: Any,
    *,
    ignore_key_order: bool,
    int_float: bool,
    tol_dec: Decimal,
) -> bool:
    """Reference Engine: exact Decimal numeric comparison without float rounding drift."""
    if a is None or b is None:
        return a is b
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a is b
    if (type(a) is int or type(a) is float) and (type(b) is int or type(b) is float):
        if not int_float and type(a) is not type(b):
            return False
        try:
            da = Decimal(str(a))
            db = Decimal(str(b))
        except InvalidOperation:
            return False
        if tol_dec > 0:
            return _decimal_within_tol(da, db, tol_dec)
        return da.compare(db) == 0
    if type(a) is str and type(b) is str:
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(
            _json_decimal_eq(
                x, y, ignore_key_order=ignore_key_order, int_float=int_float, tol_dec=tol_dec
            )
            for x, y in zip(a, b, strict=True)
        )
    if isinstance(a, dict) and isinstance(b, dict):
        if ignore_key_order:
            if set(a.keys()) != set(b.keys()):
                return False
        elif list(a.keys()) != list(b.keys()):
            return False
        return all(
            _json_decimal_eq(
                a[k],
                b[k],
                ignore_key_order=ignore_key_order,
                int_float=int_float,
                tol_dec=tol_dec,
            )
            for k in a.keys()
        )
    return False


def _json_equiv_eval(rule: dict[str, Any], inp: dict[str, Any], engine: str) -> bool:
    if engine == "canonical":
        return _json_equiv_canonical(rule, inp)
    if rule["actual"] not in inp or rule["expected"] not in inp:
        return False
    raw_a = inp[rule["actual"]]
    raw_b = inp[rule["expected"]]
    strip_fences = rule.get("strip_code_fences", False)
    ignore_key_order = rule.get("ignore_key_order", True)
    ignore_whitespace = rule.get("ignore_whitespace", True)
    int_float = rule.get("numeric_int_float_equiv", True)
    tol = rule.get("numeric_tolerance", 0.0)
    tol_frac = _to_fraction(tol)
    ignore_fields = frozenset(rule.get("ignore_fields", ()))
    require_valid = rule.get("require_valid_json", True)

    if isinstance(raw_a, str) and strip_fences:
        m = _CODE_FENCE_RE.match(raw_a)
        if m:
            raw_a = m.group(1)
    if isinstance(raw_b, str) and strip_fences:
        m = _CODE_FENCE_RE.match(raw_b)
        if m:
            raw_b = m.group(1)

    ok_a, val_a = _parse_json_candidate(raw_a)
    ok_b, val_b = _parse_json_candidate(raw_b)
    if not (ok_a and ok_b):
        return False if require_valid else raw_a == raw_b

    if (
        not ignore_whitespace
        and isinstance(raw_a, str)
        and isinstance(raw_b, str)
        and not ignore_fields
    ):
        if ignore_key_order:
            if _raw_ws_style(raw_a) != _raw_ws_style(raw_b):
                return False
        elif not int_float and tol_frac == 0:
            return raw_a == raw_b
        elif _raw_ws_style(raw_a) != _raw_ws_style(raw_b):
            return False

    val_a = _strip_ignored(val_a, ignore_fields)
    val_b = _strip_ignored(val_b, ignore_fields)
    if engine == "reference":
        return _json_decimal_eq(
            val_a,
            val_b,
            ignore_key_order=ignore_key_order,
            int_float=int_float,
            tol_dec=Decimal(str(tol)),
        )
    return _json_structural_eq(
        val_a,
        val_b,
        ignore_key_order=ignore_key_order,
        int_float=int_float,
        tol_frac=tol_frac,
    )


def _eval_num_expr(expr: Any, inp: dict[str, Any]) -> Fraction | None:
    if isinstance(expr, str):
        val = inp.get(expr)
        if type(val) is int:
            return Fraction(val)
        if type(val) is float and math.isfinite(val):
            return Fraction(str(val))
        return None
    op, payload = next(iter(expr.items()))
    if op == "const":
        return _to_fraction(payload)
    left = _eval_num_expr(payload[0], inp)
    right = _eval_num_expr(payload[1], inp)
    if left is None or right is None:
        return None
    if op == "add":
        return left + right
    if op == "sub":
        return left - right
    if op == "max":
        return max(left, right)
    return min(left, right)


def _compare_values(left: Any, op: str, right: Any) -> bool:
    if op == "<=":
        return left <= right
    if op == "<":
        return left < right
    if op == ">=":
        return left >= right
    if op == ">":
        return left > right
    if op == "==":
        return left == right
    return left != right


def _eval_threshold(rule: dict[str, Any], inp: dict[str, Any], engine: str) -> bool:
    left = _eval_num_expr(rule["left"], inp)
    right = _eval_num_expr(rule["right"], inp)
    if left is None or right is None:
        return False
    op = rule["op"]
    if engine == "structural":
        # Independent exact margin comparison: 0 <op> (right - left).
        return _compare_values(Fraction(0), op, right - left)
    if engine == "reference":
        # Independent cross-multiplied integer comparison over exact rationals.
        return _compare_values(
            left.numerator * right.denominator, op, right.numerator * left.denominator
        )
    return _compare_values(left, op, right)


def _has_numeric_float_literal(text: str) -> bool:
    """Detect decimal point or scientific exponent inside JSON number tokens (outside strings)."""
    in_str = False
    escape = False
    in_num = False
    for ch in text:
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
            in_num = False
            continue
        if ch in "-0123456789":
            in_num = True
            continue
        if in_num and ch in ".eE":
            return True
        if in_num and ch == "+":
            continue
        in_num = False
    return False


def _json_hint_eval(rule: dict[str, Any], inp: dict[str, Any]) -> bool:
    """Purely syntactic indicators used by challenger shortlisting signals."""
    a = inp.get(rule["actual"])
    b = inp.get(rule["expected"])
    if not (isinstance(a, str) and isinstance(b, str)) or a == b:
        return False
    kind = rule["kind"]
    if kind == "whitespace_only":
        return _raw_ws_stripped(a) == _raw_ws_stripped(b)
    if kind == "reordered_tokens":
        ws_a, ws_b = _raw_ws_stripped(a), _raw_ws_stripped(b)
        return (
            ws_a != ws_b
            and len(ws_a) == len(ws_b)
            and sorted(ws_a) == sorted(ws_b)
        )
    # numeric_notation: differing raw representations where at least one side has
    # a JSON float/exponent number token outside string literals and shares keys.
    if not (_has_numeric_float_literal(a) or _has_numeric_float_literal(b)):
        return False
    ok_a, va = _parse_json_candidate(a)
    ok_b, vb = _parse_json_candidate(b)
    ws_a, ws_b = _raw_ws_stripped(a), _raw_ws_stripped(b)
    return (
        ok_a
        and ok_b
        and isinstance(va, dict)
        and isinstance(vb, dict)
        and set(va.keys()) == set(vb.keys())
        and ws_a != ws_b
        and sorted(ws_a) != sorted(ws_b)
    )


def eval_rule(rule: dict[str, Any], inp: dict[str, Any], *, engine: str = "canonical") -> bool:
    """Safely evaluate a validated declarative rule against row['input']."""
    kind = rule["type"]
    if kind == "json_equiv":
        return _json_equiv_eval(rule, inp, engine)
    if kind == "threshold_cmp":
        return _eval_threshold(rule, inp, engine)
    if kind == "field_eq":
        if rule["left"] not in inp:
            return False
        left = inp[rule["left"]]
        if "right" in rule:
            if rule["right"] not in inp:
                return False
            right = inp[rule["right"]]
        else:
            right = rule["value"]
        if isinstance(left, str) and isinstance(right, str):
            if rule.get("strip_whitespace", False):
                left, right = left.strip(), right.strip()
            if rule.get("case_insensitive", False):
                left, right = left.lower(), right.lower()
            return left == right
        if rule.get("strict_type", True):
            return type(left) is type(right) and left == right
        if type(left) is bool or type(right) is bool:
            return type(left) is type(right) and left is right
        return left == right
    if kind == "set_overlap":
        actual = inp.get(rule["actual"])
        expected = inp.get(rule["expected"])
        if not (isinstance(actual, list) and isinstance(expected, list)):
            return False
        top_k = rule.get("top_k")
        sliced = actual[:top_k] if top_k is not None else actual
        try:
            # Tag booleans separately so True/False remain disjoint from 1/0.
            exp_set = {(type(item) is bool, item) for item in expected}
            sliced_keys = [(type(item) is bool, item) for item in sliced]
            if rule.get("exact_match", False):
                return set(sliced_keys) == exp_set
            distinct = rule.get("distinct", True)
            min_hits = rule.get("min_hits", len(exp_set))
            if distinct:
                return len(set(sliced_keys) & exp_set) >= min_hits
            return sum(1 for item in sliced_keys if item in exp_set) >= min_hits
        except TypeError:
            return False
    if kind == "string_rule":
        actual = inp.get(rule["actual"])
        if not isinstance(actual, str):
            return False
        if "expected" in rule:
            target = inp.get(rule["expected"])
            if not isinstance(target, str):
                return False
        else:
            target = rule["value"]
        op = rule["op"]
        if op == "equals" or op == "raw_json_eq":
            return actual == target
        if op == "equals_stripped":
            return actual.strip() == target.strip()
        if op == "starts_with":
            return actual.startswith(target)
        if op == "ends_with":
            return actual.endswith(target)
        return target in actual
    if kind == "json_hint":
        return _json_hint_eval(rule, inp)
    if kind == "all":
        return all(eval_rule(sub, inp, engine=engine) for sub in rule["rules"])
    if kind == "any":
        return any(eval_rule(sub, inp, engine=engine) for sub in rule["rules"])
    if kind == "not":
        return not eval_rule(rule["rule"], inp, engine=engine)
    raise ValueError(f"Unknown rule type: {kind!r}")


# ---------------------------------------------------------------------------
# Spec adapter & validation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AuditSpecAdapter:
    raw: dict[str, Any]
    spec_digest: str
    task_id: str
    methods: tuple[str, str]
    strategies: tuple[str, str]
    roots: tuple[str, ...]
    _rows: tuple[dict[str, Any], ...]
    _v1: tuple[bool, ...]
    _v2: tuple[bool, ...]

    def records(self) -> list[dict[str, Any]]:
        return [
            dict(id=r["id"], archived=r["archived"], input=r["input"])
            for r in self._rows
        ]

    def published(self, version: str) -> tuple[bool, ...]:
        _require(version in ("v1", "v2"), "Unknown version")
        return self._v1 if version == "v1" else self._v2

    def reference(self, row: dict[str, Any]) -> bool:
        return eval_rule(self.raw["rule"], row["input"], engine="reference")

    def truth(self, method: str) -> str:
        _require(method in self.methods, "Unknown audit method")
        engine = "canonical" if method == self.methods[0] else "structural"
        return "".join(
            "1" if eval_rule(self.raw["rule"], r["input"], engine=engine) else "0"
            for r in self._rows
        )

    def miner_check(self, row: dict[str, Any]) -> bool:
        return eval_rule(self.raw["rule"], row["input"], engine="structural")

    def root_cause(self, row: dict[str, Any]) -> str:
        for entry in self.raw["root_rules"]:
            if eval_rule(entry["when"], row["input"], engine="canonical"):
                return entry["root"]
        raise ValueError(f"No root_rule matched disagreed record {row['id']!r}")

    def investigate(self, strategy: str, seed: int, version: str = "v1") -> list[dict[str, Any]]:
        _require(strategy in self.strategies, "Unknown audit strategy")
        _require(version in ("v1", "v2"), "Unknown audit version")
        sig = self.raw["signals"][strategy]
        flt = sig.get("filter_archived")
        candidates = [
            dict(id=r["id"], archived=r["archived"], input=r["input"])
            for r in self._rows
            if flt is None or r["archived"] is flt
        ]
        rng = random.Random(seed)
        rng.shuffle(candidates)
        ids = _select_candidates(candidates, sig, LIMIT)
        mapping = {r["id"]: r for r in self._rows}
        if version == "v2":
            decisions = dict(zip(mapping, self._v2, strict=True))
            return [
                dict(
                    case=key,
                    proposed=not decisions[key],
                    record_sha256=digest(mapping[key]),
                )
                for key in ids
                if self.miner_check(mapping[key]) != decisions[key]
            ]
        return [
            dict(
                case=key,
                proposed=not mapping[key]["archived"],
                record_sha256=digest(mapping[key]),
            )
            for key in ids
        ]

    def manifest(self) -> dict[str, Any]:
        cap = self.raw["capability"]
        rows = self.records()
        extra: dict[str, Any] = {}
        if "prefix_tokens" in cap:
            extra["prefix_tokens"] = cap["prefix_tokens"]
        if "deadline_us" in cap:
            extra["deadline_us"] = cap["deadline_us"]
        return dict(
            task=self.task_id,
            protocol="bb-community-2",
            rows=len(rows),
            records_sha256=digest(rows),
            graders={
                "v1": digest("".join("1" if x else "0" for x in self._v1)),
                "v2": digest("".join("1" if x else "0" for x in self._v2)),
            },
            roots=list(self.roots),
            oracle=self.raw["oracle"],
            source=self.raw["source"],
            implementation="declarative-spec-v1",
            synthetic=self.raw["synthetic"],
            spec_id=self.raw["id"],
            spec_version=self.raw["version"],
            spec_title=self.raw["title"],
            spec_digest=self.spec_digest,
            domain=cap["domain"],
            test=cap["test"],
            **extra,
        )


def _select_candidates(
    candidates: list[dict[str, Any]], sig: dict[str, Any], limit: int
) -> list[str]:
    kind = sig["type"]
    if kind == "diversity_buckets":
        picked: list[str] = []
        seen: set[str] = set()
        bucket_lists: list[list[dict[str, Any]]] = [
            [r for r in candidates if eval_rule(rule, r["input"], engine="canonical")]
            for rule in sig["buckets"]
        ]
        # Round-robin one hit per syntactic risk bucket with independent cursors.
        cursors = [0] * len(bucket_lists)
        while len(picked) < limit:
            progressed = False
            for bi, items in enumerate(bucket_lists):
                cursor = cursors[bi]
                while cursor < len(items) and items[cursor]["id"] in seen:
                    cursor += 1
                if cursor < len(items):
                    key = items[cursor]["id"]
                    picked.append(key)
                    seen.add(key)
                    cursors[bi] = cursor + 1
                    progressed = True
                    if len(picked) == limit:
                        return picked
                else:
                    cursors[bi] = cursor
            if not progressed:
                break
        for r in candidates:
            if len(picked) == limit:
                break
            if r["id"] not in seen:
                picked.append(r["id"])
                seen.add(r["id"])
        return picked

    def score(row: dict[str, Any]) -> Fraction | float:
        inp = row["input"]
        if kind == "numeric_field":
            val = _eval_num_expr(sig["expr"], inp)
            return val if val is not None else float("-inf")
        if kind == "boolean_rule":
            return 1.0 if eval_rule(sig["rule"], inp, engine="canonical") else 0.0
        if kind == "string_diff_metric":
            left = inp.get(sig["left"])
            right = inp.get(sig["right"])
            if not (isinstance(left, str) and isinstance(right, str)):
                return 0.0
            metric = sig["metric"]
            if metric == "abs_len_diff":
                return float(abs(len(left) - len(right)))
            if metric == "whitespace_delta":
                ws_l = sum(ch.isspace() for ch in left)
                ws_r = sum(ch.isspace() for ch in right)
                return float(abs(ws_l - ws_r))
            return float(len(left))
        # weighted_sum
        total = 0.0
        for term in sig["terms"]:
            if eval_rule(term["rule"], inp, engine="canonical"):
                total += float(term["weight"])
        return total

    ordered = sorted(candidates, key=score, reverse=True)
    return [r["id"] for r in ordered[:limit]]


def validate_spec(raw: dict[str, Any]) -> AuditSpecAdapter:
    """Strictly validate a declarative AuditSpec dict and build an immutable adapter."""
    _check_keys(raw, _TOP_KEYS, _OPTIONAL_TOP_KEYS, "audit_spec")
    _check_json_finite(raw, "audit_spec")
    size = len(canonical(raw))
    _require(size <= MAX_SPEC_BYTES, f"Audit spec exceeds {MAX_SPEC_BYTES} bytes ({size})")
    _require(raw["schema"] == SCHEMA, f"Unsupported audit spec schema: {raw['schema']!r}")
    spec_id = raw["id"]
    _require(
        isinstance(spec_id, str) and bool(_SLUG_RE.fullmatch(spec_id)),
        "Audit spec id must match ^[a-z0-9][a-z0-9-]{1,47}$",
    )
    _require(_is_nonempty_str(raw["title"], 120), "Audit spec title invalid")
    _require(_is_nonempty_str(raw["version"], 32), "Audit spec version invalid")
    _require(_is_nonempty_str(raw["oracle"], 200), "Audit spec oracle invalid")
    _require(_is_nonempty_str(raw["source"], 200), "Audit spec source invalid")
    _require(type(raw["synthetic"]) is bool, "Audit spec synthetic must be bool")

    cap = raw["capability"]
    _check_keys(cap, _CAPABILITY_KEYS, _OPTIONAL_CAPABILITY_KEYS, "capability")
    _require(_is_nonempty_str(cap["domain"], 64), "capability.domain invalid")
    _require(_is_nonempty_str(cap["test"], 64), "capability.test invalid")
    for k in _OPTIONAL_CAPABILITY_KEYS:
        if k in cap:
            _require(_is_int(cap[k]) and cap[k] > 0, f"capability.{k} must be positive int")

    methods = raw["methods"]
    _require(
        isinstance(methods, list)
        and len(methods) == 2
        and len(set(methods)) == 2
        and all(isinstance(m, str) and _IDENT_RE.fullmatch(m) for m in methods),
        "methods must be 2 distinct lowercase identifiers",
    )
    strategies = raw["strategies"]
    _require(
        isinstance(strategies, list)
        and len(strategies) == 2
        and len(set(strategies)) == 2
        and all(isinstance(s, str) and _IDENT_RE.fullmatch(s) for s in strategies),
        "strategies must be 2 distinct lowercase identifiers",
    )
    signals = raw["signals"]
    _require(
        isinstance(signals, dict) and set(signals) == set(strategies),
        "signals must define one entry for each strategy",
    )
    for name in strategies:
        _validate_signal(signals[name], f"signals.{name}")

    roots = raw["roots"]
    _require(
        isinstance(roots, list)
        and 1 <= len(roots) <= MAX_ROOTS
        and all(_is_nonempty_str(r, 80) for r in roots)
        and len(set(roots)) == len(roots),
        f"roots must contain 1 to {MAX_ROOTS} unique non-empty strings",
    )
    root_set = set(roots)

    _validate_rule(raw["rule"], "rule")
    if "v2_rule" in raw:
        _validate_rule(raw["v2_rule"], "v2_rule")

    root_rules = raw["root_rules"]
    _require(
        isinstance(root_rules, list) and len(root_rules) >= 1,
        "root_rules must be a non-empty list",
    )
    for i, entry in enumerate(root_rules):
        _check_keys(entry, _ROOT_RULE_KEYS, None, f"root_rules[{i}]")
        _require(
            entry["root"] in root_set,
            f"root_rules[{i}].root {entry['root']!r} not declared in roots",
        )
        _validate_rule(entry["when"], f"root_rules[{i}].when")

    records = raw["records"]
    _require(
        isinstance(records, list) and 1 <= len(records) <= MAX_RECORDS,
        f"records must contain 1 to {MAX_RECORDS} entries",
    )
    seen_ids: set[str] = set()
    rows: list[dict[str, Any]] = []
    for i, rec in enumerate(records):
        _check_keys(rec, _RECORD_KEYS, None, f"records[{i}]")
        rid = rec["id"]
        _require(
            isinstance(rid, str) and bool(_RECORD_ID_RE.fullmatch(rid)),
            f"records[{i}].id invalid: {rid!r}",
        )
        _require(rid not in seen_ids, f"Duplicate record id: {rid!r}")
        seen_ids.add(rid)
        _require(type(rec["archived"]) is bool, f"records[{i}].archived must be bool")
        _require(isinstance(rec["input"], dict), f"records[{i}].input must be an object")
        rows.append(dict(id=rid, archived=rec["archived"], input=rec["input"]))

    claimed = raw["spec_digest"]
    _require(
        isinstance(claimed, str) and bool(_HEX64_RE.fullmatch(claimed)),
        "spec_digest must be a 64-character lowercase hex SHA-256 string",
    )
    actual = compute_spec_digest(raw)
    _require(claimed == actual, "Audit spec digest mismatch")

    v2_rule = raw.get("v2_rule", raw["rule"])
    v1_bits = tuple(r["archived"] for r in rows)
    v2_bits = tuple(eval_rule(v2_rule, r["input"], engine="canonical") for r in rows)
    adapter = AuditSpecAdapter(
        raw=json.loads(canonical(raw)),
        spec_digest=actual,
        task_id=f"{SPEC_TASK_PREFIX}{spec_id}@{actual}",
        methods=(methods[0], methods[1]),
        strategies=(strategies[0], strategies[1]),
        roots=tuple(roots),
        _rows=tuple(rows),
        _v1=v1_bits,
        _v2=v2_bits,
    )
    # Ensure every disagreed v1/v2 row resolves to a declared root cause up front.
    for i, row in enumerate(rows):
        truth_val = adapter.reference(row)
        if row["archived"] != truth_val or v2_bits[i] != truth_val:
            adapter.root_cause(row)
    return adapter


def load_spec(path: str | Path, *, register: bool = True) -> AuditSpecAdapter:
    """Load, strictly validate, and optionally register a JSON AuditSpec file."""
    spec_path = Path(path)
    _require(spec_path.is_file(), f"Audit spec file not found: {spec_path}")
    size = spec_path.stat().st_size
    _require(size <= MAX_SPEC_BYTES * 4, f"Audit spec file too large: {size} bytes")
    data = spec_path.read_bytes()
    try:
        raw = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=_no_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid JSON in audit spec: {exc}") from exc
    adapter = validate_spec(raw)
    if register:
        from subnet.tasks import register_spec

        register_spec(adapter)
    return adapter


def parse_spec_task_id(task: str) -> tuple[str, str]:
    match = _SPEC_TASK_RE.fullmatch(task)
    _require(match is not None, f"Invalid declarative spec task id: {task!r}")
    assert match is not None
    return match.group(1), match.group(2)
