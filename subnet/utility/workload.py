"""Shared workload for the prospective scheduler-choice experiment."""

from subnet.infra.common import PREFIX, SCHEDULES

DEADLINE_US = 8_403_088
FROZEN = {"first_token": "round_robin", "complete_prefix": "serial"}
BASE_SHA = "0d319badd1b9db18547a995de099623c557f0a944e7a077556ab8d7f70293589"
TOPICS = (
    "batching",
    "caching",
    "load balancing",
    "request queues",
    "logging",
    "retry budgets",
    "timeouts",
    "observability",
)


def prompt(index):
    return (
        f"Write a short operator guide for service team {index:03d}. "
        f"Explain how {TOPICS[index % len(TOPICS)]} affects a language model API. "
        f"Assume an arrival rate of {3 + index} requests per second. "
        "Give two measurable examples in at least eighty words."
    )


def bursts():
    for pair in range(4):
        order = SCHEDULES if pair in (0, 3) else SCHEDULES[::-1]
        for size in (8, 2) if pair % 2 == 0 else (2, 8):
            start = 10 * pair + (8 if size == 2 else 0)
            yield pair, list(range(start, start + size)), order


def schedule(name, size):
    if name == "serial":
        return [i for i in range(size) for _ in range(PREFIX)]
    if name != "round_robin":
        raise ValueError("Unknown schedule")
    return list(range(size)) * PREFIX
