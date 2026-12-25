"""Discover a versioned audit for a specific need, or report an evidence gap.

The included catalog is a curated local snapshot. Only application-owned task
adapters run. A passing audit cannot establish downstream business utility.
"""

import argparse
import json
from dataclasses import asdict, dataclass

from bounty.protocol import ROOT, digest
from subnet.market import certificate_active
from subnet.proof import verify_bundle
from subnet.tasks import INFRA, MATH, RETRIEVAL, is_spec_task, require

SOURCES = {
    INFRA: "evidence/infra/localnet.json",
    MATH: "evidence/subnet/localnet.json",
    RETRIEVAL: "evidence/subnet/archive/retrieval.json",
}


@dataclass(frozen=True)
class Need:
    domain: str
    test: str
    version: str = "v2"
    prefix_tokens: int | None = None
    deadline_us: int | None = None


def capability(task, spec):
    data = spec["benchmark"]
    if is_spec_task(task):
        return Need(
            data["domain"],
            data["test"],
            prefix_tokens=data.get("prefix_tokens"),
            deadline_us=data.get("deadline_us"),
        )
    if task == INFRA:
        return Need(
            "inference",
            "complete-prefix",
            prefix_tokens=data["prefix_tokens"],
            deadline_us=data["deadline_us"],
        )
    if task == MATH:
        return Need("mathematics", "exact-rational-final-answer")
    require(task == RETRIEVAL, "Unlisted task")
    return Need("retrieval", "two-distinct-hits-at-two")


def examples():
    from subnet.infra.analysis import recorded

    return {
        "infra": Need(
            "inference",
            "complete-prefix",
            prefix_tokens=32,
            deadline_us=recorded()["deadline_us"],
        ),
        "math": Need("mathematics", "exact-rational-final-answer"),
        "retrieval": Need("retrieval", "two-distinct-hits-at-two"),
        "coding": Need("coding", "repository-maintenance"),
        "robotics": Need("robotics", "inspection-on-site"),
        "research": Need("mathematics", "proof-validity"),
    }


def inspect_offer(bundle, revocation=None):
    result = verify_bundle(bundle)
    doc = bundle["market"]
    spec = doc["contract"]
    bench = spec["benchmark"]
    task = bench["task"]
    require(
        result["certificate"] is not None and "v2" in result["versions"],
        "No eligible release certificate",
    )
    status = result["versions"]["v2"]
    cert = result["certificate"]
    require(
        bundle["chain"]
        and status["reviewers"] == 2
        and status["covered"] == bench["rows"]
        and status["coverage"] == 1
        and not status["unresolved"]
        and not status["changes"],
        "A version-specific, complete audit and a chain observation are required",
    )
    require(
        cert["evidence"]["version"] == "v2"
        and cert["evidence"]["scope"] == digest(spec),
        "Certificate and benchmark differ",
    )
    active = certificate_active(doc, revocation) if revocation else not cert["revoked"]
    return dict(
        task=task,
        need=asdict(capability(task, spec)),
        certificate=cert["id"],
        issuer=doc["validator"],
        active_at_snapshot=active,
        rows=bench["rows"],
        source=bench.get(
            "source",
            "synthetic retrieval fixture"
            if bench["synthetic"]
            else "public VSR numeric archive",
        ),
        data_digest=bench["records_sha256"],
        grade_digest=bench["graders"]["v2"],
        unresolved=status["unresolved"],
        audit_count=status["reviewers"],
        local_netuid=bundle["chain"]["binding"]["netuid"],
        business_outcomes=None,
    )


def catalog():
    entries = []
    for task, source in SOURCES.items():
        bundle = json.loads((ROOT / source).read_bytes())
        item = inspect_offer(bundle)
        require(
            item["task"] == task, "The catalog link resolves to a different contract"
        )
        entries.append(dict(**item, receipt=source))
    return entries


def match(need, offers, *, field_evidence=False):
    selection = [
        o for o in offers if o["active_at_snapshot"] and o["need"] == asdict(need)
    ]
    if not selection:
        return dict(
            status="no_matching_audit",
            matches=[],
            next_step="request a scoped audit",
            utility=None,
        )
    if field_evidence:
        return dict(
            status="field_trial_needed",
            matches=[],
            next_step="validate the metric against held-out buyer outcomes",
            utility=None,
        )
    return dict(
        status="audited_scope_only",
        matches=selection,
        next_step="test suitability on the buyer's own workload",
        utility=None,
    )


def inspect_spec(spec_or_path, *, field_evidence=False):
    """Inspect a declarative AuditSpec and match its Need against local catalog offers."""
    from subnet.specs import AuditSpecAdapter, load_spec, validate_spec

    if isinstance(spec_or_path, AuditSpecAdapter):
        adapter = spec_or_path
    elif isinstance(spec_or_path, dict):
        adapter = validate_spec(spec_or_path)
    else:
        adapter = load_spec(spec_or_path, register=False)
    info = adapter.manifest()
    need = capability(adapter.task_id, {"benchmark": info})
    return dict(
        scope="spec_only",
        task=adapter.task_id,
        spec_id=info["spec_id"],
        spec_digest=info["spec_digest"],
        title=info["spec_title"],
        version=info["spec_version"],
        rows=info["rows"],
        roots=info["roots"],
        methods=list(adapter.methods),
        strategies=list(adapter.strategies),
        oracle=info["oracle"],
        source=info["source"],
        synthetic=info["synthetic"],
        graders=info["graders"],
        need=asdict(need),
        **match(need, catalog(), field_evidence=field_evidence),
    )


def main():
    templates = examples()
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--need", choices=list(templates))
    target.add_argument(
        "--spec",
        help="Path to a declarative AuditSpec JSON file to inspect and match",
    )
    parser.add_argument(
        "--field-evidence",
        action="store_true",
        help="Require measured downstream business utility",
    )
    args = parser.parse_args()
    if args.spec:
        print(
            json.dumps(
                inspect_spec(args.spec, field_evidence=args.field_evidence),
                indent=2,
            )
        )
        return
    need = templates[args.need]
    print(
        json.dumps(
            dict(
                need=asdict(need),
                **match(need, catalog(), field_evidence=args.field_evidence),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
