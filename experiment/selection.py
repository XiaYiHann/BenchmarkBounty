"""Order candidates from answer syntax, before consulting the exact verdict."""

import random
from collections import Counter
from itertools import chain, islice, zip_longest
from math import gcd

from bounty.math500 import vsr

FORMS = ("latex_style", "decimal_fraction", "unreduced_fraction")
METHODS = ("random", *FORMS, "round_robin", "exact_scan")
BUDGETS = (6, 12, 24)


def styled(s):
    return s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


def signals(r):
    """Only use the text of eligible, lexically unequal pairs."""
    a, b = r["answer"], r["reference"]

    def frac(s):
        return "/" in s or "frac" in s

    return (
        styled(a) == styled(b),
        ("." in a and frac(b)) or ("." in b and frac(a)),
        frac(a) and frac(b) and any(gcd(*vsr.product_ratio(x)) > 1 for x in (a, b)),
    )


def form(r):
    return next((f for f, on in zip(FORMS, signals(r)) if on), "other")


def schedules(pool, masks, seed, k, oracle=None):
    """All policies have the same fill order. Neither scores nor ids drive priority."""
    order = list(range(len(pool)))
    random.Random(seed).shuffle(order)
    yield "random", order[:k]

    def front(first):
        seen = set()
        for i in chain(first, order):
            if i is not None and i not in seen:
                seen.add(i)
                yield i

    queues = []
    for pos, name in enumerate(FORMS):
        queue = [i for i in order if masks[i][pos]][:k]
        queues.append(queue)
        yield name, list(islice(front(queue), k))
    merged = chain.from_iterable(zip_longest(*queues))
    yield "round_robin", list(islice(front(merged), k))
    if oracle is not None:
        yield "exact_scan", list(islice(front((i for i in order if i in oracle)), k))


def propose(rows, method, seed, limit):
    """Select without using the verifier. Returns public record IDs."""
    if method not in METHODS[:-1] or limit < 1:
        raise ValueError("Unknown miner or nonpositive budget")
    pool = [r for r in rows if r["answer"] != r["reference"]]
    masks = [signals(r) for r in pool]
    for name, ix in schedules(pool, masks, seed, limit):
        if name == method:
            return [pool[i]["id"] for i in ix]


def compare(rows, seeds=1000):
    pool = [r for r in rows if r["answer"] != r["reference"]]
    masks = [signals(r) for r in pool]
    valid = {i for i, r in enumerate(pool) if r["exact"]}
    types = {i: form(pool[i]) for i in valid}
    sums = {k: {m: Counter() for m in METHODS} for k in BUDGETS}
    for seed in range(seeds):
        for method, order in schedules(pool, masks, seed, max(BUDGETS), valid):
            for k in BUDGETS:
                hit = [i for i in order[:k] if i in valid]
                sums[k][method].update(
                    rows=len(hit),
                    questions=len({pool[i]["problem_id"] for i in hit}),
                    forms=len({types[i] for i in hit}),
                    root_found=int(bool(hit)),
                )
    return dict(
        seeds=seeds,
        initial_rows=len(rows),
        candidates=len(pool),
        confirmed=len(valid),
        screen_matches={f: sum(mask[j] for mask in masks) for j, f in enumerate(FORMS)},
        rows_screened_after_pool={
            m: 0 if m == "random" else len(pool) for m in METHODS
        },
        screening_passes={
            m: (0 if m == "random" else 3 if m == "round_robin" else 1) for m in METHODS
        },
        full_verification_per_version=len(rows),
        by_budget={
            str(k): dict(
                submitted=min(k, len(pool)),
                means={
                    m: {key: v / seeds for key, v in stats.items()}
                    for m, stats in result.items()
                },
            )
            for k, result in sums.items()
        },
    )
