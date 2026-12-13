"""Two disjoint signing teams per version, with a finding veto."""

from copy import deepcopy

import pytest

from bounty.protocol import ROOT, canonical
from subnet import community
from subnet.audit import load
from subnet.tasks import INFRA, MATH, RETRIEVAL


@pytest.fixture(scope="module")
def view():
    return community.community_snapshot()


def test_registry_snapshot_and_scope(view):
    assert canonical(view) == canonical(load(community.DIRECTORY, "at-issuance.json"))
    cases = view["releases"]
    for task, count in [(INFRA, 3), (MATH, 3), (RETRIEVAL, 1)]:
        v1, v2 = cases[task]["v1"], cases[task]["v2"]
        assert v1["scope"] != v2["scope"] and v1["open_causes"]
        assert v1["status"] == "blocked_by_finding" and not v1["selected"]
        assert v2["teams"] == count and len(set(v2["selected"])) == count
        assert (v2["status"] == "meets_two_team_policy") == (count >= 2)
        assert v2["status"] != "single_team_only" or task == RETRIEVAL
        for e in v2["evidence"]:
            assert e["reviewed_digest"] == e["release_digest"] and not e["findings"]
            assert len(set([e["issuer"], *e["workers"]])) == 5
    assert view["single_validator_per_subnet"] and not view["distinct_operators_proven"]
    assert view["field_utility"] is None


def test_detached_notice_removes_only_its_own_vote(view):
    withdrawn = community.community_snapshot(example_withdrawal=True)
    assert canonical(withdrawn) == canonical(
        load(community.DIRECTORY, "after-notice.json")
    )
    for task in (MATH, RETRIEVAL):
        assert withdrawn["releases"][task] == view["releases"][task]
    v2 = withdrawn["releases"][INFRA]["v2"]
    notice = load(ROOT / "evidence/settlement", "revoked.json")
    assert v2["withdrawn"] == [notice["data"]["certificate"]]
    assert v2["teams"] == 2 and not set(v2["selected"]) & set(v2["withdrawn"])
    assert v2["status"] == "meets_two_team_policy"
    subset = [r for r in v2["evidence"] if r["netuid"] in (4, 10)]
    assert community.decide(INFRA, "v2", subset)["status"] == "single_team_only"


def test_mixed_versions_and_conflicts_do_not_count(view):
    base = view["releases"][MATH]["v2"]["evidence"]
    a = base[0]
    same = community.decide(MATH, "v2", [a, a, a])
    assert same["teams"] == 1 and same["orders"] == 1
    with pytest.raises(ValueError, match="Cross-release"):
        community.decide(INFRA, "v2", base)
    with pytest.raises(ValueError, match="Cross-release"):
        community.decide(MATH, "v1", base)
    with pytest.raises(ValueError, match="Conflicting"):
        community.decide(MATH, "v2", [*base, {**a, "outcome": "withdrawn"}])
    issue = {
        **a,
        "order": "other",
        "outcome": "finding",
        "certificate": None,
        "findings": ["counterexample"],
    }
    blocked = community.decide(MATH, "v2", [*base, issue])
    assert blocked["status"] == "blocked_by_finding"
    assert not blocked["teams"] and not blocked["selected"]


def test_disjoint_key_packing_does_not_depend_on_first_match(view):
    a, b, c = deepcopy(view["releases"][INFRA]["v2"]["evidence"])
    a["workers"][0] = b["workers"][1]
    a["workers"][1] = c["issuer"]
    assert community.decide(INFRA, "v2", [a, b])["teams"] == 1
    assert (
        set(community.independent([a, b, c]))
        == set(community.independent([b, c, a]))
        == {b["certificate"], c["certificate"]}
    )


def test_receipt_must_match_the_pinned_source_even_with_valid_signatures():
    entries = community.read_registry()
    entry = entries[0]
    source = load(ROOT, entry["receipt"])
    for key in ("netuid", "commitment_blake2b", "issuer"):
        changed = {**entry, key: entries[1][key]}
        with pytest.raises(ValueError, match="Unrecognized"):
            list(community.observations(changed, source, {}))
    source["market"]["result"]["paid"]["1"] += 1
    with pytest.raises(ValueError):
        list(community.observations(entry, source, {}))
