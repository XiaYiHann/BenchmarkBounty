"""Apply a buyer's two-team acceptance policy to signed version audits.

Every observation comes from a pinned local chain receipt. An endorsement
requires an actual certificate. A signed finding against the same version
takes priority over positive votes. These public keys belong to a local demo.
"""

import argparse
import json
from itertools import combinations
from pathlib import Path

from bounty.protocol import ROOT, canonical, digest
from subnet.audit import load
from subnet.exchange import WINDOW
from subnet.market import certificate_active
from subnet.proof import verify_bundle
from subnet.tasks import TASKS, manifest, require

DIRECTORY = ROOT / "evidence/community"
REGISTRY_DIGEST = "6f3be483452b39499787331d6c89871810fca6e150ec74c563c8092f1ebf6618"
THRESHOLD = 2


def release_key(task, version):
    """Budget, signer and order are intentionally excluded. The grading scope is fixed."""
    require(version in ("v1", "v2") and task in TASKS, "Unknown release")
    return digest(dict(benchmark=manifest(task), version=version))


def read_registry():
    entries = load(DIRECTORY, "registry.json")
    require(digest(entries) == REGISTRY_DIGEST, "Unknown evidence registry")
    return entries


def observations(entry, bundle, notices):
    """Yield policy inputs only after verifying the outer proof and every inner job."""
    verify_bundle(bundle)
    chain = bundle["chain"]
    market = bundle["market"]
    require(
        chain
        and chain["binding"]["netuid"] == entry["netuid"]
        and entry["issuer"] == market["validator"]
        and entry["commitment_blake2b"] == chain["commitment_blake2b"],
        "Unrecognized issuer, subnet or commitment",
    )
    jobs = [market]
    in_window = {}
    if market.get("kind") == WINDOW:
        jobs = [market["launch"], *market["reviews"]]
        in_window = market["withdrawals"]
    for doc in jobs:
        spec = doc["contract"]
        task = spec["benchmark"]["task"]
        result = doc["result"]
        cert = result["certificate"]
        cid = cert["id"] if cert else None
        active = False
        if cert:
            notice = notices.get(cid)
            internal = in_window.get(task)
            if internal and internal["data"]["certificate"] == cid:
                notice = internal
            active = certificate_active(doc, notice)
        for version, verdict in result["versions"].items():
            bound = cert is not None and cert["evidence"]["version"] == version
            require(
                verdict["covered"] == spec["benchmark"]["rows"]
                and verdict["coverage"] == 1
                and verdict["reviewers"] == 2,
                "Incomplete review",
            )
            if verdict["unresolved"]:
                outcome = "finding"
            elif not bound:
                outcome = "no_endorsement"
            else:
                outcome = "endorsed" if active else "withdrawn"
            yield dict(
                task=task,
                version=version,
                scope=release_key(task, version),
                instance=entry["instance"],
                netuid=entry["netuid"],
                receipt=entry["receipt"],
                anchor=entry["commitment_blake2b"],
                order=spec["order"],
                certificate=cid if bound else None,
                issuer=doc["validator"],
                workers=sorted(spec["registry"].values()),
                outcome=outcome,
                covered=verdict["covered"],
                changes=verdict["changes"],
                findings=verdict["unresolved"],
                reviewed_digest=verdict["agreement_sha256"],
                release_digest=verdict["release_sha256"],
            )


def independent(endorsements):
    """Find the largest set of non-overlapping signers in this small pinned catalog."""
    require(len(endorsements) <= 16, "Use a bounded review catalog")
    candidates = sorted(endorsements, key=lambda x: x["certificate"])
    for k in range(len(candidates), 0, -1):
        for group in combinations(candidates, k):
            keys = {
                address for row in group for address in [row["issuer"], *row["workers"]]
            }
            if len(keys) == 5 * k:
                return [row["certificate"] for row in group]
    return []


def decide(task, version, records):
    scope = release_key(task, version)
    facts = {}
    for row in records:
        require(
            row["task"] == task and row["version"] == version and row["scope"] == scope,
            "Cross-release evidence",
        )
        ident = (row["issuer"], row["order"])
        require(
            ident not in facts or facts[ident] == row,
            "Conflicting evidence for the same order",
        )
        facts[ident] = row
    unique = list(facts.values())
    approved = [r for r in unique if r["outcome"] == "endorsed"]
    roots = sorted({cause for r in unique for cause in r["findings"]})
    # Preserve the reports for inspection but never expose a passing team
    # count to a buyer if this exact scope has an unresolved finding.
    selected = [] if roots else independent(approved)
    if roots:
        status = "blocked_by_finding"
    elif len(selected) >= THRESHOLD:
        status = "meets_two_team_policy"
    elif selected:
        status = "single_team_only"
    else:
        status = "no_active_endorsement"
    core = dict(
        task=task,
        version=version,
        scope=scope,
        required_teams=THRESHOLD,
        status=status,
        selected=selected,
        teams=len(selected),
        orders=len(unique),
        open_causes=roots,
        withdrawn=sorted(
            r["certificate"] for r in unique if r["outcome"] == "withdrawn"
        ),
    )
    return {**core, "decision_digest": digest(core), "evidence": unique}


def community_snapshot(*, example_withdrawal=False):
    notices = {}
    if example_withdrawal:
        example = load(ROOT / "evidence/settlement", "revoked.json")
        notices[example["data"]["certificate"]] = example
    records = []
    for entry in read_registry():
        bundle = json.loads((ROOT / entry["receipt"]).read_bytes())
        records.extend(observations(entry, bundle, notices))
    require(
        set(notices)
        <= {r["certificate"] for r in records if r["outcome"] == "withdrawn"},
        "Unknown notice",
    )
    releases = {}
    for task in TASKS:
        releases[task] = {}
        for version in ["v1", "v2"]:
            group = [
                r for r in records if r["task"] == task and r["version"] == version
            ]
            releases[task][version] = decide(task, version, group)
    return dict(
        schema="benchmark-bounty/community/v1",
        method="buyer policy over signed local audit snapshots",
        registry_digest=REGISTRY_DIGEST,
        required_teams=THRESHOLD,
        distinct_operators_proven=False,
        single_validator_per_subnet=True,
        field_utility=None,
        example_withdrawal=example_withdrawal,
        releases=releases,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--example-withdrawal",
        action="store_true",
        help="Include the detached demo notice",
    )
    op = p.add_mutually_exclusive_group()
    op.add_argument(
        "--check", action="store_true", help="Check against the saved buyer view"
    )
    op.add_argument("--out", type=Path, help="A new JSON file")
    args = p.parse_args()
    view = community_snapshot(example_withdrawal=args.example_withdrawal)
    if args.check:
        name = "after-notice.json" if args.example_withdrawal else "at-issuance.json"
        require(
            canonical(view) == canonical(load(DIRECTORY, name)), "Outdated buyer view"
        )
        for task, versions in view["releases"].items():
            print(
                task,
                *(f"{v} {r['status']} ({r['teams']})" for v, r in versions.items()),
            )
        print("PASS", view["schema"], digest(view))
        return
    text = json.dumps(view, ensure_ascii=False, indent=2)
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
