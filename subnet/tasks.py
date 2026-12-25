"""Benchmark adapters for a fixed, publicly reproducible audit contract.

The validator samples and replays individual cases independently of both audit
methods. The v1 public archive has a single payable fix. A second, synthetic
retrieval fixture tests a different metric and two independently payable fixes.
The scheduling workload tests a deadline contract with measured GPU timings.
"""

import random
from functools import lru_cache

from bounty.math500 import vsr
from bounty.protocol import digest
from experiment.selection import propose

MATH = "vsr-math500"
RETRIEVAL = "retrieval-at-2"
INFRA = "inference-deadline"
EARLY = "serving/first-token-versus-complete-prefix"
TASKS = (MATH, RETRIEVAL, INFRA)
_SPEC_REGISTRY = {}


class _StrategiesDict(dict):
    def __contains__(self, key):
        return super().__contains__(key) or key in _SPEC_REGISTRY

    def __getitem__(self, key):
        if super().__contains__(key):
            return super().__getitem__(key)
        if key in _SPEC_REGISTRY:
            return _SPEC_REGISTRY[key].strategies
        raise KeyError(key)


STRATEGIES = _StrategiesDict(
    {
        MATH: ("round_robin", "random"),
        RETRIEVAL: ("repeated", "tail"),
        INFRA: ("long_tail", "late_start"),
    }
)


def is_spec_task(task):
    return isinstance(task, str) and task.startswith("spec:")


def register_spec(adapter):
    _SPEC_REGISTRY[adapter.task_id] = adapter
    return adapter.task_id


def _spec_adapter(task):
    adapter = _SPEC_REGISTRY.get(task)
    require(adapter is not None, f"Unregistered declarative spec task: {task!r}")
    return adapter


def methods(task):
    if is_spec_task(task):
        return _spec_adapter(task).methods
    if task == INFRA:
        return ("delivery_time", "remaining_budget")
    return ("cross", "symbolic")


POLICY = "bb-community-2"
DUP = "recall/duplicate-hit"
DEPTH = "recall/off-cutoff"
LIMIT = 3


def require(condition, message):
    if not condition:
        raise ValueError(message)


@lru_cache(None)
def records(task):
    if is_spec_task(task):
        return _spec_adapter(task).records()
    if task == MATH:
        return vsr.scope(vsr.contract())
    if task == INFRA:
        from subnet.infra.analysis import measurements, recorded

        return measurements(recorded())
    require(task == RETRIEVAL, "Unsupported task")
    # The synthetic legacy metric counts all hits, including duplicates and
    # documents below rank two. The task requires two distinct hits in top two.
    examples = [
        ("R1", "AAB", "AB"),
        ("R2", "CXC", "CD"),
        ("R3", "ABX", "AB"),
        ("R4", "XAB", "AB"),
        ("R5", "CXD", "CD"),
        ("R6", "XYZ", "AB"),
        ("R7", "ABB", "AB"),
        ("R8", "XAY", "AB"),
    ]
    return [
        dict(
            id=i,
            ranking=list(rank),
            relevant=list(gold),
            archived=sum(x in gold for x in rank) >= 2,
        )
        for i, rank, gold in examples
    ]


def roots(task):
    if is_spec_task(task):
        return list(_spec_adapter(task).roots)
    if task == MATH:
        return [vsr.CAUSE]
    if task == INFRA:
        return [EARLY]
    require(task == RETRIEVAL, "Unsupported task")
    return [DUP, DEPTH]


def reference(task, r):
    """Validator's independent predicate, applied only to challenged/disputed and sampled rows."""
    if is_spec_task(task):
        return _spec_adapter(task).reference(r)
    if task == MATH:
        return vsr.fraction_value(r["answer"]) == vsr.fraction_value(r["reference"])
    if task == INFRA:
        return r["tokens"] == 32 and r["end_us"] <= r["deadline_us"]
    return len(set(r["ranking"][:2]) & set(r["relevant"])) == 2


def root_cause(task, r):
    if is_spec_task(task):
        return _spec_adapter(task).root_cause(r)
    if task == MATH:
        return vsr.CAUSE
    if task == INFRA:
        return EARLY
    distinct = set(x for x in r["ranking"] if x in r["relevant"])
    return DUP if len(distinct) < 2 else DEPTH


def grade(task, v):
    require(v in ("v1", "v2"), "Unknown version")
    if is_spec_task(task):
        return _spec_adapter(task).published(v)
    rows = records(task)
    if v == "v1":
        return tuple(r["archived"] for r in rows)
    if task == MATH:
        return tuple(
            vsr.reduced(r["answer"]) == vsr.reduced(r["reference"]) for r in rows
        )
    if task == INFRA:
        return tuple(
            r["tokens"] == 32 and r["end_us"] - r["deadline_us"] <= 0 for r in rows
        )
    return tuple(all(d in r["ranking"][:2] for d in r["relevant"]) for r in rows)


@lru_cache(None)
def published(task, v):
    return grade(task, v)


def bits(values):
    return "".join("1" if x else "0" for x in values)


def truth(task, method):
    """Distinct implementations in separate processes. Never reads validator labels."""
    if is_spec_task(task):
        return _spec_adapter(task).truth(method)
    rows = records(task)
    if task == MATH:
        if method == "cross":
            verdict = vsr.cross_check(rows)
        elif method == "symbolic":
            # The repair pass has its own parser subprocess, even on identical inputs.
            vsr.math_result.cache_clear()
            verdict = vsr.math_result()["labels"]
        else:
            raise ValueError("Unknown audit method")
        return bits(verdict[r["id"]] for r in rows)
    if task == INFRA:
        if method == "delivery_time":
            return bits(
                r["tokens"] == 32
                and max(r["first_us"], r["end_us"]) <= r["deadline_us"]
                for r in rows
            )
        require(method == "remaining_budget", "Invalid deadline audit")
        return bits(
            r["tokens"] == 32
            and r["deadline_us"] - r["first_us"] >= r["end_us"] - r["first_us"]
            for r in rows
        )
    if method == "cross":
        return bits(
            len(dict.fromkeys(x for x in r["ranking"][:2] if x in r["relevant"])) == 2
            for r in rows
        )
    require(method == "symbolic", "Unknown audit method")
    return bits(sorted(r["relevant"]) == sorted(r["ranking"][:2]) for r in rows)


def audit(task, method, version):
    """Execute the named release and report a version-specific disagreement map."""
    observed = bits(grade(task, version))
    labels = truth(task, method)
    changes = [
        i for i, (x, y) in enumerate(zip(observed, labels, strict=True)) if x != y
    ]
    return dict(
        method=method,
        grade_sha256=digest(observed),
        labels=labels,
        changes=changes,
        edition=version,
    )


def miner_check(task, row):
    """A miner-side check of its shortlist without the validator's reference."""
    if is_spec_task(task):
        return _spec_adapter(task).miner_check(row)
    if task == MATH:
        a, b = vsr.product_ratio(row["answer"])
        c, d = vsr.product_ratio(row["reference"])
        return a * d == b * c
    if task == INFRA:
        remaining = row["deadline_us"] - row["first_us"]
        return row["tokens"] == 32 and row["end_us"] - row["first_us"] <= remaining
    require(task == RETRIEVAL, "Unsupported task")
    return sorted(row["ranking"][:2]) == sorted(row["relevant"])


def investigate(task, strategy, seed, version="v1"):
    if is_spec_task(task):
        return _spec_adapter(task).investigate(strategy, seed, version)
    rows = records(task)
    if task == MATH:
        ids = propose(rows, strategy, seed, LIMIT)
    elif task == INFRA:
        # Compare suspect prefixes in the stream, without consulting the
        # reference implementation or hardcoding request IDs.
        require(strategy in STRATEGIES[INFRA], "Unknown scheduler audit policy")
        signals = {
            "long_tail": lambda r: r["end_us"] - r["first_us"],
            "late_start": lambda r: r["first_us"],
        }
        candidates = [r for r in rows if r["archived"]]
        random.Random(seed).shuffle(candidates)
        candidates.sort(key=signals[strategy], reverse=True)
        ids = [r["id"] for r in candidates[:LIMIT]]
    else:
        # Select by syntactic risk signals, never by a hardcoded case index.
        r = list(rows)
        random.Random(seed).shuffle(r)
        if strategy == "repeated":
            r.sort(key=lambda x: len(set(x["ranking"])) == len(x["ranking"]))
        elif strategy == "tail":
            r.sort(
                key=lambda x: (
                    not (
                        x["ranking"][2] in x["relevant"] and len(set(x["ranking"])) == 3
                    )
                )
            )
        else:
            raise ValueError("Unknown retrieval strategy")
        ids = [x["id"] for x in r if x["archived"]][:LIMIT]
    mapping = {r["id"]: r for r in rows}
    if version == "v2":
        # A clean-release buyer purchases a fresh audit. A miner can abstain
        # when none of its shortlisted cases contradicts the release.
        decisions = dict(zip(mapping, published(task, version), strict=True))
        return [
            dict(
                case=key,
                proposed=not decisions[key],
                record_sha256=digest(mapping[key]),
            )
            for key in ids
            if miner_check(task, mapping[key]) != decisions[key]
        ]
    require(version == "v1", "Unknown audit version")
    return [
        dict(
            case=key,
            proposed=not mapping[key]["archived"],
            record_sha256=digest(mapping[key]),
        )
        for key in ids
    ]


@lru_cache(None)
def manifest(task):
    if is_spec_task(task):
        return _spec_adapter(task).manifest()
    rows = records(task)
    extra = {}
    if task == INFRA:
        from subnet.infra.analysis import TRACE_SHA256

        extra = dict(
            source="measured decode timing on controlled prompts",
            trace_sha256=TRACE_SHA256,
            deadline_us=rows[0]["deadline_us"],
            prefix_tokens=32,
        )
    return dict(
        task=task,
        protocol=POLICY,
        rows=len(rows),
        records_sha256=digest(rows),
        graders={v: digest(bits(published(task, v))) for v in ("v1", "v2")},
        roots=roots(task),
        oracle={
            MATH: "exact rational value",
            RETRIEVAL: "two distinct relevant hits in top two",
            INFRA: "deliver all 32 generated tokens by the common release deadline",
        }[task],
        implementation="signed-miners-v1",
        synthetic=task == RETRIEVAL,
        **extra,
    )


def editions(single_version=None):
    require(single_version in (None, "v1", "v2"), "Unsupported audit version")
    return [single_version] if single_version else ["v1", "v2"]


def valid_budget(points):
    return type(points) is int and 10 <= points <= 10000 and points % 10 == 0


def contract(
    task,
    order,
    registry,
    seed,
    draws,
    chain=None,
    *,
    single_version=None,
    budget_points=100,
    audit_spec=None,
):
    require(
        valid_budget(budget_points), "Budget must be 10 to 10000 points in steps of 10"
    )
    versions = editions(single_version)
    adapter = None
    if audit_spec is not None:
        from subnet.specs import validate_spec

        adapter = validate_spec(audit_spec)
        require(task == adapter.task_id, "Task ID does not match embedded audit spec")
    elif is_spec_task(task):
        adapter = _spec_adapter(task)
    require(
        (adapter is not None or task in TASKS) and type(seed) is int and 0 <= seed < 1000,
        "Bad benchmark or seed",
    )
    require(
        set(registry) == {"1", "2", "3", "4"} and len(set(registry.values())) == 4,
        "Four different registered identities required",
    )
    require(
        set(draws) == set(versions)
        and len(set(draws.values())) == len(versions)
        and all(len(x) == 64 for x in draws.values()),
        "A distinct sealed draw is required for each version",
    )
    benchmark = adapter.manifest() if adapter is not None else manifest(task)
    spec_methods = adapter.methods if adapter is not None else methods(task)
    row_count = len(adapter.records()) if adapter is not None else len(records(task))
    spec = dict(
        order=order,
        benchmark=benchmark,
        registry=registry,
        seed=seed,
        policies=dict(zip(("3", "4"), spec_methods, strict=True)),
        draw_commitments=draws,
        roles={"1": "challenge", "2": "challenge", "3": "audit", "4": "audit"},
        version_order=versions,
        budget=budget_points * 100,
        priority="first valid sealed position, split simultaneous ties",
        audit_per_version_per_uid=budget_points * 15 // 2,
        bounty=budget_points * 70,
        units="hundredths of one simulated point",
        max_reports=LIMIT,
        sample_size=min(64, row_count),
        call_timeout=60,
    )
    if adapter is not None:
        spec["audit_spec"] = adapter.raw
    if chain is not None:
        from subnet.localchain import GENESIS

        require(
            chain["genesis"] == GENESIS
            and chain["network"] == "local"
            and type(chain["netuid"]) is int
            and chain["netuid"] > 1
            and set(chain["uid_by_actor"]) == set(registry)
            and type(chain["registered_at"]) is int
            and chain["registered_at"] > 0
            and all(
                type(uid) is int
                for uid in [*chain["uid_by_actor"].values(), chain["validator_uid"]]
            )
            and set(chain["uid_by_actor"].values()) | {chain["validator_uid"]}
            == set(range(5)),
            "Invalid local registrations",
        )
        spec["chain"] = chain
    return spec


def check_contract(spec):
    task = spec["benchmark"]["task"]
    embedded = spec.get("audit_spec")
    if is_spec_task(task) or embedded is not None:
        require(embedded is not None, "Declarative spec task requires embedded audit_spec")
        from subnet.specs import validate_spec

        adapter = validate_spec(embedded)
        require(task == adapter.task_id, "Task ID does not match embedded audit spec")
        expected = contract(
            task,
            spec["order"],
            spec["registry"],
            spec["seed"],
            spec["draw_commitments"],
            spec.get("chain"),
            budget_points=spec["budget"] // 100,
            single_version=spec["version_order"][0]
            if len(spec["version_order"]) == 1
            else None,
            audit_spec=embedded,
        )
        require(digest(spec) == digest(expected), "Contract mismatch")
        register_spec(adapter)
        return task
    expected = contract(
        task,
        spec["order"],
        spec["registry"],
        spec["seed"],
        spec["draw_commitments"],
        spec.get("chain"),
        budget_points=spec["budget"] // 100,
        single_version=spec["version_order"][0]
        if len(spec["version_order"]) == 1
        else None,
    )
    require(digest(spec) == digest(expected), "Contract mismatch")
    return task
