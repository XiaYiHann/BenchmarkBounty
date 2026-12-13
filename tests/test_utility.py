"""New requests measure lab delivery. The selection remains fixed."""

import pytest

from subnet.utility import analysis
from subnet.utility.workload import DEADLINE_US, FROZEN


def test_paired_evidence_by_load_and_tradeoff():
    report = analysis.checked_report()
    assert (
        report["selection"]
        == FROZEN
        == {"first_token": "round_robin", "complete_prefix": "serial"}
    )
    assert report["deadline_us"] == 8403088 and report["paired_inputs"] == 40
    assert report["measurements"] == 80 and report["eos_prefixes"] == 0
    assert (
        report["lab_only"]
        and report["field_utility"] is None
        and not report["affects_payout"]
    )
    main, control = report["by_load"]["8"], report["by_load"]["2"]
    assert main["requests"] == 32
    assert main["policies"] == {
        "round_robin": {"first": 32, "complete": 0},
        "serial": {"first": 20, "complete": 16},
    }
    assert main["completed_delta"] == 16 and main["first_token_delta"] == -12
    assert main["paired_completion_deltas"] == [4] * 4
    assert control["requests"] == 8 and control["paired_completion_deltas"] == [0] * 4
    assert not control["strict_improvement"]
    assert all(r == {"first": 8, "complete": 8} for r in control["policies"].values())


@pytest.mark.parametrize(
    "case",
    [
        "deadline",
        "policy",
        "source",
        "model",
        "dropped",
        "shuffled",
        "truncated",
        "corrupt_clock",
        "output",
        "input",
        "id",
        "pair",
        "load",
        "eos",
    ],
)
def test_fail_closed_on_changes_to_the_saved_experiment(case):
    trace = analysis.read_trace()
    runs = trace["runs"]
    if case == "deadline":
        trace["deadline_us"] += 1
    if case == "policy":
        trace["chosen"]["complete_prefix"] = "round_robin"
    if case == "source":
        trace["source_sha256"]["subnet/utility/measure.py"] = "a" * 64
    if case == "model":
        trace["model"] = "substitution"
    if case == "dropped":
        runs.pop()
    if case == "shuffled":
        runs[0], runs[1] = runs[1], runs[0]
    if case == "truncated":
        runs[0]["arrival_us"].pop()
    if case == "corrupt_clock":
        runs[0]["arrival_us"][42] = 0
    if case == "output":
        runs[0]["rows"][0]["token_sha256"] = "a" * 64
    if case == "eos":
        runs[0]["rows"][0]["eos_seen"] = True
    if case == "input":
        for r in runs[:2]:
            r["rows"][0]["input_sha256"] = r["rows"][1]["input_sha256"]
    if case == "id":
        for r in runs[:2]:
            r["rows"][0]["request"] = 7
    if case == "pair":
        runs[6]["pair"] += 1
    if case == "load":
        runs[6]["load"] = 4
    with pytest.raises(ValueError):
        analysis.assess(trace)


def test_inclusive_deadline_and_alternative_schedule_reconstruction():
    times = [DEADLINE_US - 31 + i for i in range(64)]
    assert analysis.delivery({"arrival_us": times}, 2, "serial") == dict(
        first=1, complete=1
    )
    assert analysis.delivery({"arrival_us": times}, 2, "round_robin") == dict(
        first=2, complete=0
    )
