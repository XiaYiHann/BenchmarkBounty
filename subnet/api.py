"""Verified, local JSON contract for a desk, a CLI or a read-only demo client.

No routes create orders, change a ledger or submit transactions. Source
snapshots are verified before being projected into JSON.
"""

import argparse
import json
import threading
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from bounty.protocol import ACTORS, ROOT, canonical, digest
from subnet.audit import audit_examples
from subnet.community import community_snapshot
from subnet.discovery import SOURCES, examples, inspect_offer, match
from subnet.economy import economic_summary
from subnet.infra.analysis import measurements, recorded, summarize
from subnet.proof import check_epoch
from subnet.tasks import INFRA, MATH, RETRIEVAL, require
from subnet.utility.analysis import checked_report

CASES = {"infra": INFRA, "math": MATH, "retrieval": RETRIEVAL}
SCHEMA = "benchmark-bounty/summary/v1"
ADVERSARIAL_SCHEMA = "benchmark-bounty/adversarial/v1"
SPECS_SCHEMA = "benchmark-bounty/specs/v1"
STATIC = ROOT / "evidence/subnet/summary.json"
SPECS_DIR = ROOT / "examples" / "specs"

_ADVERSARIAL_LOCK = threading.Lock()
_ADVERSARIAL_BYTES: bytes | None = None


def _adversarial_bytes() -> bytes:
    """Lazily compute and cache canonical JSON from subnet.adversarial.run_all()."""
    global _ADVERSARIAL_BYTES
    if _ADVERSARIAL_BYTES is not None:
        return _ADVERSARIAL_BYTES
    with _ADVERSARIAL_LOCK:
        if _ADVERSARIAL_BYTES is None:
            from subnet.adversarial import run_all

            _ADVERSARIAL_BYTES = canonical(run_all())
        return _ADVERSARIAL_BYTES


def adversarial_summary():
    """Return a fresh copy of the cached deterministic adversarial report."""
    return json.loads(_adversarial_bytes())


def specs_catalog():
    """List bundled declarative AuditSpec fixtures with canonical digests."""
    from subnet.specs import load_spec

    items = []
    if SPECS_DIR.is_dir():
        for path in sorted(SPECS_DIR.glob("*.json")):
            adapter = load_spec(path, register=False)
            items.append(
                dict(
                    spec_id=adapter.raw["id"],
                    spec_digest=adapter.spec_digest,
                    title=adapter.raw["title"],
                    record_count=len(adapter.records()),
                    root_causes=list(adapter.roots),
                    filename=path.name,
                )
            )
    return dict(schema=SPECS_SCHEMA, specs=items)


def case_detail(name):
    """Return a fresh serializable result, with explicit units and scope."""
    task = CASES[name]
    filename = SOURCES[task]
    raw = (ROOT / filename).read_bytes()
    bundle = json.loads(raw)
    offer = inspect_offer(bundle)
    require(offer["task"] == task, "Wrong audit adapter")
    doc = bundle["market"]
    contract = doc["contract"]
    result = doc["result"]
    chain = bundle["chain"]
    binding = chain["binding"]
    epoch = check_epoch(doc, chain)
    nodes = []
    for uid in ("1", "2", "3", "4"):
        chain_uid = binding["uid_by_actor"][uid]
        nodes.append(
            dict(
                actor=ACTORS[int(uid)],
                role=contract["roles"][uid],
                slot=uid,
                uid=chain_uid,
                hotkey=contract["registry"][uid],
                points=result["paid"].get(uid, 0) / 100,
                proposed_weight=result["proposed_weights"].get(uid, 0),
                incentive_share=epoch["miner_incentive"].get(str(chain_uid), 0),
                miner_emission_share=epoch["miner_emission_split"].get(
                    str(chain_uid), 0
                ),
            )
        )
    versions = {
        v: {
            k: s[k]
            for k in (
                "covered",
                "reviewers",
                "coverage",
                "original_positive",
                "reviewed_positive",
                "changes",
                "unresolved",
                "recomputed",
                "agreement_sha256",
                "release_sha256",
            )
        }
        for v, s in result["versions"].items()
    }
    claims = []
    for r in result["claims"]:
        award = sum(
            tx["amount"]
            for tx in result["ledger"]
            if tx["kind"] == "bounty"
            and tx["uid"] == r["uid"]
            and r["status"] in ("first", "shared")
            and tx["ref"] == f"{r['root']}/{r['uid']}"
        )
        claims.append(dict(**r, points=award / 100))
    transfers = [
        {**{k: v for k, v in t.items() if k != "amount"}, "points": t["amount"] / 100}
        for t in result["ledger"]
    ]
    return dict(
        name=name,
        receipt=filename,
        receipt_sha256=sha256(raw).hexdigest(),
        offer=offer,
        versions=versions,
        nodes=nodes,
        claims=claims,
        ledger=transfers,
        order=contract["order"],
        status="verified_snapshot",
        budget_points=contract["budget"] / 100,
        paid_points=sum(result["paid"].values()) / 100,
        refund_points=result["refund"] / 100,
        balance_points=result["balance"] / 100,
        signed_exchanges=sum(t["response"] is not None for t in doc["transcript"]),
        root_count=len(result["winners"]),
        simulation=True,
        chain=dict(
            network="local",
            instance="A" if task == MATH else "B",
            runtime=chain["runtime"],
            netuid=binding["netuid"],
            validator_uid=binding["validator_uid"],
            validator_emission_share=epoch["validator_fraction_of_total_emission"],
            weights_block=int(chain["transactions"][-2]["extrinsic_id"].split("-")[0]),
            commitment_block=chain["commitment"]["block"],
            yuma_block=epoch["block"],
            finalized_block=chain["read_at"],
            block_hash=chain["read_hash"],
            incentive=chain["state"]["Incentive"],
            emission_raw=chain["state"]["Emission"],
            commitment_blake2b=chain["commitment_blake2b"],
            real_tokens=False,
        ),
    )


def infra_rows():
    """One row per measured request and policy. Time is in integer microseconds."""
    rows = measurements(recorded())
    return [
        dict(
            id=r["id"],
            request=r["request"],
            group=r["group"],
            schedule=r["schedule"],
            first_us=r["first_us"],
            end_us=r["end_us"],
            deadline_us=r["deadline_us"],
            v1=r["archived"],
            v2=r["tokens"] == 32 and r["end_us"] <= r["deadline_us"],
            token_sha256=r["token_sha256"],
        )
        for r in rows
    ]


def snapshot():
    audit_examples()
    data = {name: case_detail(name) for name in CASES}
    timing = summarize(recorded())
    require(
        data["infra"]["versions"]["v1"]["changes"] == timing["primary"]["differences"],
        "Wrong trace",
    )
    return dict(
        schema=SCHEMA,
        title="Benchmark Bounty",
        context="local development, single validator per order",
        cases=data,
        infra=timing,
        field_utility=None,
        real_tokens=False,
    )


def endpoints(doc):
    """Generate the immutable responses once per local server."""
    offers = [d["offer"] for d in doc["cases"].values()]
    routes = {
        "/v1/summary": doc,
        "/v1/economy": economic_summary(),
        "/v1/community": community_snapshot(),
        "/v1/community?withdrawal=1": community_snapshot(example_withdrawal=True),
        "/v1/utility": checked_report(),
        **{"/v1/cases/" + k: v for k, v in doc["cases"].items()},
        "/v1/infra/rows": infra_rows(),
    }
    for need, query in examples().items():
        for field in (True, False):
            routes["/v1/discover/" + need + ("?field=1" if field else "")] = match(
                query, offers, field_evidence=field
            )
    return {k: canonical(v) for k, v in routes.items()}


def server(port):
    require(
        type(port) is int and (port == 0 or 1024 <= port <= 65535),
        "Invalid loopback port",
    )
    responses = endpoints(snapshot())

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/v1/adversarial":
                result = _adversarial_bytes()
                status = 200
            elif self.path == "/v1/specs":
                result = canonical(specs_catalog())
                status = 200
            else:
                result = responses.get(self.path)
                status = 200 if result is not None else 404
                if result is None:
                    result = b'{"error":"unknown path"}'
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(result)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(result)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--case", choices=CASES)
    group.add_argument("--rows", action="store_true")
    group.add_argument(
        "--economy",
        action="store_true",
        help="Check the signed batch and single-version orders",
    )
    group.add_argument(
        "--adversarial",
        action="store_true",
        help="Run and emit the deterministic adversarial security and economic report",
    )
    group.add_argument(
        "--specs",
        action="store_true",
        help="List bundled declarative AuditSpec fixtures and canonical digests",
    )
    group.add_argument(
        "--check", action="store_true", help="Compare the saved view with its sources"
    )
    group.add_argument(
        "--serve",
        type=int,
        metavar="PORT",
        help="Serve verified read-only snapshots on loopback",
    )
    p.add_argument("--out", type=Path, help="Write a new JSON file instead of stdout")
    args = p.parse_args()
    if args.serve is not None:
        with server(args.serve) as http:
            print(
                f"Verified snapshot · http://127.0.0.1:{http.server_port}/v1/summary",
                flush=True,
            )
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                return
    doc = (
        case_detail(args.case)
        if args.case
        else infra_rows()
        if args.rows
        else economic_summary()
        if args.economy
        else adversarial_summary()
        if args.adversarial
        else specs_catalog()
        if args.specs
        else snapshot()
    )
    if args.check:
        require(
            canonical(doc) == canonical(json.loads(STATIC.read_bytes())),
            "Saved summary is stale",
        )
        print("PASS", SCHEMA, digest(doc))
        return
    data = json.dumps(doc, indent=2, ensure_ascii=False)
    if args.out:
        with args.out.open("x") as out:
            out.write(data + "\n")
    else:
        print(data)


if __name__ == "__main__":
    main()
