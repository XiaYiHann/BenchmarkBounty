"""Generate one local, synthetic receipt without starting the frontend."""

import json

from protocol import publish
from service import report, transition


def run():
    order = publish("MiniMath", 100)
    transition(order, "challenge", uid=1, case="Q1A")
    transition(order, "challenge", uid=2, case="Q2A")
    for version in ("v1", "v2"):
        if version == "v2":
            transition(order, "repair")
        transition(order, "verify")
        for uid in (3, 4):
            transition(order, "audit", uid=uid)
        transition(order, "settle")
    return report(order)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False))
