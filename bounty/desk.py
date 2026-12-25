"""Targon-inspired local web console and JSON API for Benchmark Bounty.

Serves the interactive frontend on 127.0.0.1:8519 backed directly by the existing
transactional ledger, VSR archive, miner arena and signed HTTP subnet.
"""

from __future__ import annotations

import argparse
import html as _html
import importlib.metadata
import json
import os
import secrets
import sqlite3
import subprocess
import threading
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from bounty.audit import validator
from bounty.ledger import certificate, commerce, rewards
from bounty.ledger.service import Store, report
from bounty.math500 import vsr, vsr_data
from bounty.orders import competition, vsr_trial
from bounty.protocol import ACTORS, ROOT, active, canonical, digest

WEB_DIR = ROOT / "web"
EVIDENCE_DIR = ROOT / "evidence"
VSR_EVIDENCE = EVIDENCE_DIR / "vsr"
SPECS_DIR = ROOT / "examples" / "specs"
FEATURED_ORDER_ID = "9bc96353c9aa4aeb807b44e855816882"
MAX_BODY_BYTES = 64 * 1024
MAX_SPEC_DIFF_ROWS = 40

PROMPTS = {
    "M266": "从 1 到 100 等概率选一个整数，选中 3 的倍数的概率是多少？",
    "M162": "从 1 到 100 等概率选一个整数，能被 2 整除且不能被 3 整除的概率是多少？",
    "M326": "计算 sin(arcsin 0.4 + arcsin 0.5) 与 sin(arcsin 0.5 − arcsin 0.4) 的乘积。",
    "M092": "七座岛各有 1/5 的藏宝概率，恰好四座有宝藏的概率是多少？",
    "M033": "公比为 3/5 的等比数列经过七次转移后的项值。",
    "M230": "由 Cauchy 不等式求对称极值条件下的参数值。",
    "M331": "三项同除 √5 后求和并取正平方根。",
    "M388": "求根号内表达式 (8−3)(2x−11) 非负时的最小 x。",
    "M496": "z = 1 + i 时复数模长之比 |4+3i| / |12+5i|。",
}

PROMPTS_EN = {
    "M266": "Pick an integer uniformly from 1 to 100. What is the probability it is divisible by 3?",
    "M162": "Pick an integer uniformly from 1 to 100. Probability divisible by 2 and not by 3?",
    "M326": "Compute sin(arcsin 0.4 + arcsin 0.5) · sin(arcsin 0.5 − arcsin 0.4).",
    "M092": "Seven islands each hide treasure with probability 1/5. Probability exactly four do?",
    "M033": "Term value of a geometric sequence with ratio 3/5 after seven transitions.",
    "M230": "Parameter value under the Cauchy–Schwarz equality condition.",
    "M331": "Sum three terms divided by √5 and take the positive square root.",
    "M388": "Minimum x making the radicand (8−3)(2x−11) non-negative.",
    "M496": "Modulus ratio |4+3i| / |12+5i| when z = 1 + i.",
}

_INDEX_EN_REPLACEMENTS = (
    ('<html lang="zh-CN">', '<html lang="en">'),
    ('<body data-lang="zh">', '<body data-lang="en">'),
    ('title="返回评测广场"', 'title="Back to Marketplace"'),
    ('aria-label="主导航"', 'aria-label="Primary navigation"'),
    ('data-tab="market" type="button">评测广场</button>', 'data-tab="market" type="button">Marketplace</button>'),
    ('悬赏任务 <span class="nav-badge"', 'Bounties <span class="nav-badge"'),
    ('data-tab="protocol" type="button">协议与验真</button>', 'data-tab="protocol" type="button">Protocol</button>'),
    ('data-tab="verify" type="button">验证与证据</button>', 'data-tab="verify" type="button">Verify &amp; Proofs</button>'),
    ('data-lang-btn="en" type="button" aria-pressed="false">EN</button>', 'data-lang-btn="en" type="button" aria-pressed="true">EN</button>'),
    ('data-lang-btn="zh" class="lang-btn active" type="button" aria-pressed="true">中文</button>', 'data-lang-btn="zh" class="lang-btn" type="button" aria-pressed="false">中文</button>'),
    ('Local Devnet · 4+1 · 模拟积分', 'Local Devnet · 4+1 · Simulated Pts'),
    ('让每个人都能获得值得信任的评测标准', 'Open, verifiable audit standards for benchmarks'),
    ('aria-label="关闭抽屉"', 'aria-label="Close drawer"'),
)

_SUBNET_LOCK = threading.Lock()
_LAST_SUBNET_RUNS: dict[str, dict] = {}
_SECURITY_LOCK = threading.Lock()
_SECURITY_BYTES: bytes | None = None
_SPEC_RUN_LOCK = threading.Lock()


def _sdk_version() -> str:
    try:
        return importlib.metadata.version("bittensor")
    except importlib.metadata.PackageNotFoundError:
        return "11.3.11"


def _short_sig(sig: str | None) -> str:
    if not sig:
        return ""
    if len(sig) <= 22:
        return sig
    return f"{sig[:10]}…{sig[-8:]}"


def _short_key(key: str | None) -> str:
    if not key:
        return ""
    if len(key) <= 18:
        return key
    return f"{key[:8]}…{key[-6:]}"


def _vsr_problem_table(spec: dict, analysis: dict) -> list[dict]:
    derivations = json.loads((VSR_EVIDENCE / "derivations.json").read_text())
    v1 = vsr.inspect(spec, "v1")
    v2 = vsr.inspect(spec, "v2")
    rows = []
    for pid, keys in analysis["affected"].items():
        all_ids = [k for k, r in v1.items() if r["problem_id"] == pid]
        old = sum(v1[k]["accepted"] for k in all_ids)
        new = sum(v2[k]["accepted"] for k in all_ids)
        prefix = keys[0][:4]
        sample = v1[keys[0]]
        deriv = derivations.get(prefix, {})
        rows.append(
            {
                "prefix": prefix,
                "problem_id": pid,
                "sample_id": keys[0],
                "old_pass": old,
                "new_pass": new,
                "total": len(all_ids),
                "changed": len(keys),
                "form": vsr.class_of(sample),
                "answer_example": sample["answer"],
                "reference": sample["reference"],
                "value": deriv.get("value", ""),
                "method": deriv.get("method", ""),
                "prompt": PROMPTS.get(prefix, pid),
                "prompt_en": PROMPTS_EN.get(prefix, pid),
            }
        )
    rows.sort(key=lambda x: (-x["changed"], x["prefix"]))
    return rows


def _format_proof(proof: dict | None) -> dict | None:
    if not proof:
        return None
    headers = proof.get("headers", {})
    sig = headers.get("X-Bittensor-Signature", "")
    hotkey = proof.get("hotkey") or headers.get("X-Bittensor-Hotkey", "")
    return {
        "sdk_verified": bool(proof.get("sdk_verified")),
        "crypto": proof.get("crypto", "SR25519"),
        "hotkey": hotkey,
        "hotkey_short": _short_key(hotkey),
        "signature": sig,
        "signature_short": _short_sig(sig),
        "nonce": headers.get("X-Bittensor-Nonce", ""),
        "body_sha256": proof.get("body_sha256", ""),
    }


def _enrich_order(order: dict) -> dict:
    spec = order["spec"]
    is_real = vsr.real(spec)
    active_v = order["version"]
    budget = spec["budget"]
    paid = sum(t["amount"] for t in order["ledger"] if t["kind"] != "refund")
    rem = rewards.balance(order)
    refunded = budget - paid - rem

    v1_rows = vsr.inspect(spec, "v1") if is_real else validator.evaluate(spec, "v1")
    v2_rows = vsr.inspect(spec, "v2") if is_real else validator.evaluate(spec, "v2")
    total_rows = len(v1_rows)

    versions_out = {}
    for vname, st in order["versions"].items():
        v_rows = v1_rows if vname == "v1" else v2_rows
        claims_out = []
        for c in st["claims"]:
            r = v_rows.get(c["case"], {})
            claims_out.append(
                {
                    "uid": c["uid"],
                    "actor": ACTORS.get(c["uid"], f"UID {c['uid']}"),
                    "case": c["case"],
                    "status": c["status"],
                    "root": c.get("root"),
                    "answer": r.get("answer", ""),
                    "reference": r.get("reference", ""),
                    "accepted": r.get("accepted"),
                    "expected": r.get("expected") if st["checked"] else None,
                    "mismatch": r.get("mismatch") if st["checked"] else None,
                    "line": r.get("line"),
                    "problem_id": r.get("problem_id", ""),
                    "sha256": r.get("sha256", ""),
                    "proof": _format_proof(c.get("proof")),
                }
            )
        audits_out = []
        for a in st["audits"]:
            audits_out.append(
                {
                    "uid": a["uid"],
                    "actor": ACTORS.get(a["uid"], f"UID {a['uid']}"),
                    "method": a["method"],
                    "verified": bool(a["verified"]),
                    "covered": len(a["labels"]),
                    "proof": _format_proof(a.get("proof")),
                }
            )
        m = certificate.metrics(st)
        versions_out[vname] = {
            "version": vname,
            "checked": st["checked"],
            "settled": st["settled"],
            "unresolved": st["unresolved"],
            "certificate": st["certificate"],
            "external": st.get("external"),
            "mismatch_count": len(st["rows"])
            if is_real and st["checked"]
            else sum(1 for r in st["rows"].values() if r.get("mismatch"))
            if st["checked"]
            else None,
            "metrics": {
                "auditors": m["auditors"],
                "coverage": m["coverage"],
                "covered_count": round(m["coverage"] * total_rows),
                "total": total_rows,
                "unresolved": m["unresolved"],
            },
            "claims": claims_out,
            "audits": audits_out,
            "analysis": st.get("analysis"),
        }

    previous = order["versions"].get("v1", {})
    curr = active(order)
    analysis = curr.get("analysis") or previous.get("analysis")

    payload = {
        "id": order["id"],
        "created": order["created"],
        "commitment": order["commitment"],
        "revision": order["revision"],
        "version": active_v,
        "closed": order["closed"],
        "is_real": is_real,
        "dataset": spec.get("dataset", "mini"),
        "name": spec["name"],
        "model": spec.get("model", "Synthetic Model A / B"),
        "policy": spec.get("policy", "允许等值分数与有限小数"),
        "graders": {
            "v1": spec["v1"]["grader"],
            "v2": spec["v2"]["grader"],
        },
        "budget": budget,
        "paid": paid,
        "balance": rem,
        "refunded": refunded,
        "total_rows": total_rows,
        "ledger": [
            {
                **tx,
                "actor": ACTORS.get(tx["uid"], "Publisher"),
            }
            for tx in order["ledger"]
        ],
        "proposed_weights": rewards.weights(order),
        "events": order["events"],
        "market": commerce.summary(order["events"]),
        "versions": versions_out,
        "analysis": analysis,
    }

    if is_real:
        presets = [vsr.FEATURED, vsr.DUPLICATE, vsr.NEGATIVE, "M326.00", "M092.00"]
        cur_rows = v1_rows if active_v == "v1" else v2_rows
        payload["presets"] = [
            {
                "id": k,
                "prompt": PROMPTS.get(k[:4], cur_rows[k]["problem_id"]),
                "prompt_en": PROMPTS_EN.get(k[:4], cur_rows[k]["problem_id"]),
                "problem_id": cur_rows[k]["problem_id"],
                "line": cur_rows[k]["line"],
                "answer": cur_rows[k]["answer"],
                "reference": cur_rows[k]["reference"],
                "accepted": cur_rows[k]["accepted"],
                "expected": cur_rows[k]["expected"] if curr["checked"] else None,
                "mismatch": cur_rows[k]["mismatch"] if curr["checked"] else None,
                "sha256": cur_rows[k]["sha256"],
            }
            for k in presets
        ]
        if analysis:
            payload["problem_table"] = _vsr_problem_table(spec, analysis)
    else:
        def _mini_scores(rows_map: dict) -> dict:
            totals = {
                m: sum(r["accepted"] for r in rows_map.values() if r["model"] == m)
                for m in "AB"
            }
            return {
                m: {"correct": n, "total": 3, "pct": round(100 * n / 3, 1)}
                for m, n in totals.items()
            }

        payload["mini"] = {
            "items": spec["items"],
            "v1_scores": _mini_scores(v1_rows),
            "v2_scores": _mini_scores(v2_rows),
            "current_rows": {
                k: {
                    "id": k,
                    "question": r["question"],
                    "model": r["model"],
                    "answer": r["answer"],
                    "reference": r["reference"],
                    "accepted": r["accepted"],
                    "expected": r["expected"] if curr["checked"] else None,
                    "mismatch": r["mismatch"] if curr["checked"] else None,
                }
                for k, r in (v1_rows if active_v == "v1" else v2_rows).items()
            },
        }
    return payload


def _list_orders(db: Store) -> list[dict]:
    items = []
    with closing(sqlite3.connect(db.path)) as conn:
        for (raw,) in conn.execute("SELECT data FROM orders"):
            o = json.loads(raw)
            items.append(
                {
                    "id": o["id"],
                    "name": o["spec"]["name"],
                    "is_real": vsr.real(o["spec"]),
                    "version": o["version"],
                    "closed": o["closed"],
                    "revision": o["revision"],
                    "budget": o["spec"]["budget"],
                    "created": o["created"],
                    "certified": bool(
                        active(o).get("certificate")
                        and not active(o)["certificate"].get("revoked")
                    ),
                }
            )
    items.sort(key=lambda x: x["created"], reverse=True)
    return items


def _discover_localnet_proofs() -> list[dict]:
    """Read-only auto-discovery of finalized local devnet chain proof artifacts."""
    found = []
    candidates = [
        ROOT / "evidence/infra",
        ROOT / "evidence/subnet",
        ROOT / "evidence/subnet/archive",
    ]
    seen_paths: set[Path] = set()
    for folder in candidates:
        if not folder.is_dir():
            continue
        for p in sorted(folder.glob("*.json")):
            if p in seen_paths or p.stat().st_size > 2 * 1024 * 1024:
                continue
            try:
                data = json.loads(p.read_text())
            except Exception:
                continue
            chain = data.get("chain") if isinstance(data, dict) else None
            proof = None
            if isinstance(data, dict) and "raw_u16" in data and "binding" in data:
                proof = data
            elif isinstance(chain, dict) and "raw_u16" in chain and "binding" in chain:
                proof = chain
            if proof:
                seen_paths.add(p)
                found.append(
                    {
                        "file": str(p.relative_to(ROOT)),
                        "netuid": proof["binding"].get("netuid"),
                        "network": proof["binding"].get("network", "local"),
                        "genesis": proof["binding"].get("genesis"),
                        "runtime": proof.get("runtime"),
                        "read_at": proof.get("read_at"),
                        "read_hash": proof.get("read_hash"),
                        "raw_u16": proof.get("raw_u16"),
                        "normalized": proof.get("normalized"),
                        "commitment_blake2b": proof.get("commitment_blake2b"),
                        "transactions": proof.get("transactions", []),
                        "mode": proof.get("mode", "local devnet"),
                        "real_tokens": bool(proof.get("real_tokens", False)),
                    }
                )
    return found


def _load_subnet_summary() -> dict | None:
    """Load verified static summary from evidence/subnet/summary.json (or subnet.api)."""
    summary_path = EVIDENCE_DIR / "subnet" / "summary.json"
    if summary_path.is_file():
        try:
            return json.loads(summary_path.read_text())
        except Exception:
            pass
    try:
        from subnet import api as sapi

        return sapi.snapshot()
    except Exception:
        return None


def _load_infra_rows() -> list[dict]:
    rows_path = EVIDENCE_DIR / "infra" / "rows.json"
    if rows_path.is_file():
        try:
            return json.loads(rows_path.read_text())
        except Exception:
            pass
    try:
        from subnet import api as sapi

        return sapi.infra_rows()
    except Exception:
        return []


def _build_discovery_matrix(summary: dict | None) -> list[dict]:
    if not summary or not summary.get("cases"):
        return []
    try:
        from dataclasses import asdict

        from subnet import discovery as sdisc

        offers = [c["offer"] for c in summary["cases"].values() if "offer" in c]
        out = []
        for key, need in sdisc.examples().items():
            out.append(
                {
                    "key": key,
                    "need": asdict(need),
                    "integrity": sdisc.match(need, offers, field_evidence=False),
                    "utility": sdisc.match(need, offers, field_evidence=True),
                }
            )
        return out
    except Exception:
        return []


def _summarize_subnet_receipt(receipt: dict, peers: dict, elapsed_s: float) -> dict:
    spec = receipt["contract"]
    res = receipt["result"]
    task = spec["benchmark"]["task"]
    transcript_summary = []
    for item in receipt["transcript"]:
        req_h = item["request"]["headers"]
        res_pkt = item.get("response")
        res_h = res_pkt["headers"] if res_pkt else {}
        op = item["op"]
        detail = ""
        if res_pkt:
            rbody = res_pkt["body"]["result"]
            if op == "commit":
                detail = f"commit={rbody.get('commitment', '')[:16]}…"
            elif op == "reveal":
                cases = [x.get("case") for x in rbody.get("reports", [])]
                detail = f"reveal={', '.join(cases) or 'empty'}"
            elif op == "audit":
                detail = (
                    f"{rbody.get('method')} · {len(rbody.get('labels', '')):,} rows · "
                    f"{len(rbody.get('changes', []))} diffs"
                )
        else:
            detail = f"fault={item.get('fault')}"
        transcript_summary.append(
            {
                "op": op,
                "uid": item["uid"],
                "actor": ACTORS.get(int(item["uid"]), f"UID {item['uid']}"),
                "version": item["version"],
                "elapsed_ms": item["elapsed_ms"],
                "req_sig": _short_sig(req_h.get("X-Bittensor-Signature")),
                "res_sig": _short_sig(res_h.get("X-Bittensor-Signature")),
                "detail": detail,
                "ok": res_pkt is not None,
            }
        )

    versions_clean = {}
    for vname, vdata in res["versions"].items():
        versions_clean[vname] = {
            "covered": vdata["covered"],
            "reviewers": vdata["reviewers"],
            "coverage": vdata["coverage"],
            "original_positive": vdata["original_positive"],
            "reviewed_positive": vdata["reviewed_positive"],
            "changes": vdata["changes"],
            "unresolved": vdata["unresolved"],
            "recomputed": vdata["recomputed"],
            "sample_count": len(vdata["sample_indices"]),
            "agreement_sha256": vdata["agreement_sha256"],
        }

    retrieval_rows = None
    if task == "retrieval-at-2":
        from subnet import tasks as stasks

        retrieval_rows = [
            {
                "id": r["id"],
                "ranking": r["ranking"],
                "relevant": r["relevant"],
                "archived": r["archived"],
                "expected": stasks.reference(task, r),
                "mismatch": r["archived"] != stasks.reference(task, r),
                "root": stasks.root_cause(task, r)
                if r["archived"] != stasks.reference(task, r)
                else None,
            }
            for r in stasks.records(task)
        ]

    return {
        "order": spec["order"],
        "task": task,
        "seed": spec["seed"],
        "elapsed_s": round(elapsed_s, 2),
        "validator": receipt["validator"],
        "validator_short": _short_key(receipt["validator"]),
        "benchmark": spec["benchmark"],
        "sample_size": spec["sample_size"],
        "peers": {
            uid: {
                "uid": uid,
                "actor": ACTORS.get(int(uid), f"UID {uid}"),
                "role": spec["roles"][uid],
                "pid": info["pid"],
                "port": info["port"],
                "hotkey": info["hotkey"],
                "hotkey_short": _short_key(info["hotkey"]),
                "policy": spec["policies"].get(uid, "private strategy"),
            }
            for uid, info in sorted(peers.items())
        },
        "transcript": transcript_summary,
        "versions": versions_clean,
        "claims": [
            {**c, "actor": ACTORS.get(int(c["uid"]), f"UID {c['uid']}")}
            for c in res["claims"]
        ],
        "winners": res["winners"],
        "ledger": [
            {
                **tx,
                "actor": ACTORS.get(int(tx["uid"]), "Publisher")
                if str(tx["uid"]).isdigit()
                else "Publisher",
            }
            for tx in res["ledger"]
        ],
        "paid": res["paid"],
        "refund": res["refund"],
        "proposed_weights": res["proposed_weights"],
        "certificate": res["certificate"],
        "attestation_sig": _short_sig(receipt["attestation"]["signature"]),
        "verified": True,
        "simulation": True,
        "retrieval_rows": retrieval_rows,
    }


def _security_report_bytes() -> bytes:
    """Lazy-cached deterministic JSON from subnet.adversarial.run_all()."""
    global _SECURITY_BYTES
    if _SECURITY_BYTES is not None:
        return _SECURITY_BYTES
    with _SECURITY_LOCK:
        if _SECURITY_BYTES is None:
            from subnet.adversarial import run_all

            _SECURITY_BYTES = canonical(run_all())
        return _SECURITY_BYTES


def _load_specs_catalog() -> dict:
    """Return bundled declarative AuditSpec fixtures including pretty-printed JSON."""
    from subnet import specs as sspecs

    items = []
    if SPECS_DIR.is_dir():
        for path in sorted(SPECS_DIR.glob("*.json")):
            adapter = sspecs.load_spec(path, register=False)
            cap = adapter.raw["capability"]
            items.append(
                {
                    "spec_id": adapter.raw["id"],
                    "spec_digest": adapter.spec_digest,
                    "title": adapter.raw["title"],
                    "version": adapter.raw["version"],
                    "record_count": len(adapter.records()),
                    "root_causes": list(adapter.roots),
                    "methods": list(adapter.methods),
                    "strategies": list(adapter.strategies),
                    "domain": cap["domain"],
                    "test": cap["test"],
                    "oracle": adapter.raw["oracle"],
                    "source": adapter.raw["source"],
                    "synthetic": adapter.raw["synthetic"],
                    "filename": path.name,
                    "raw_json": json.dumps(adapter.raw, indent=2, ensure_ascii=False),
                }
            )
    return {"schema": "benchmark-bounty/specs-catalog/v1", "specs": items}


def _parse_spec_input(raw_input) -> dict:
    """Strictly parse a declarative spec payload from dict or JSON string."""
    from subnet import specs as sspecs

    if isinstance(raw_input, str):
        if len(raw_input.encode("utf-8")) > sspecs.MAX_SPEC_BYTES:
            raise ValueError(
                f"Audit spec JSON text exceeds {sspec_limit_label(sspecs.MAX_SPEC_BYTES)} limit."
            )
        try:
            obj = json.loads(
                raw_input,
                object_pairs_hook=sspecs._no_duplicate_keys,
                parse_constant=sspecs._reject_constant,
            )
        except (ValueError, json.JSONDecodeError) as exc:
            raise ValueError(f"Invalid JSON in audit spec: {exc}") from exc
    elif isinstance(raw_input, dict):
        obj = raw_input
    else:
        raise ValueError("Field 'spec' must be a JSON object or JSON string.")
    if not isinstance(obj, dict):
        raise ValueError("Audit spec must be a JSON object.")
    return obj


def sspec_limit_label(limit_bytes: int) -> str:
    return f"{limit_bytes // 1024} KB"


def _seal_spec_payload(raw_input) -> dict:
    """Recompute canonical spec_digest and validate without running a round."""
    from subnet import specs as sspecs

    obj = _parse_spec_input(raw_input)
    stamped = sspecs.seal_spec(obj)
    return {
        "spec_id": stamped["id"],
        "spec_digest": stamped["spec_digest"],
        "raw_json": json.dumps(stamped, indent=2, ensure_ascii=False),
    }


def _run_declarative_spec(raw_input, seed: int = 0) -> dict:
    """Validate and run an in-memory SR25519-signed round for a declarative AuditSpec."""
    import bittensor as bt

    from subnet import market as smarket
    from subnet import specs as sspecs
    from subnet import tasks as stasks
    from subnet import transport as stransport

    if type(seed) is not int or not 0 <= seed < 1000:
        raise ValueError("Seed must be an integer between 0 and 999.")

    obj = _parse_spec_input(raw_input)
    adapter = sspecs.validate_spec(obj)

    t0 = time.monotonic()
    rows = adapter.records()
    v1_bits = adapter.published("v1")
    v2_bits = adapter.published("v2")
    truth_bits = tuple(adapter.reference(r) for r in rows)
    has_v1_diff = any(v1_bits[i] != truth_bits[i] for i in range(len(rows)))
    single_version = None if has_v1_diff else "v1"
    versions = stasks.editions(single_version)
    first = versions[0]

    vkey = stransport.fresh_key()
    mkeys = {uid: stransport.fresh_key() for uid in ("1", "2", "3", "4")}
    registry = {uid: k.ss58_address for uid, k in mkeys.items()}
    draws = {v: secrets.token_hex(32) for v in versions}
    order_id = secrets.token_hex(16)
    issuer = vkey.ss58_address

    with _SPEC_RUN_LOCK:
        stasks.register_spec(adapter)
        spec = stasks.contract(
            adapter.task_id,
            order_id,
            registry,
            seed,
            {v: digest(d) for v, d in draws.items()},
            single_version=single_version,
            budget_points=100,
            audit_spec=adapter.raw,
        )
        scope = digest(spec)
        clock = max(1_700_000_000_000_000_000, time.time_ns())
        log: list[dict] = []

        def next_nonce() -> int:
            nonlocal clock
            clock += 1_000_000
            return clock

        def sign_pkt(sender, receiver_ss58: str, path: str, body: dict) -> dict:
            return {
                "headers": bt.http_auth.sign(
                    sender,
                    method="POST",
                    path=path,
                    body=canonical(body),
                    receiver_ss58=receiver_ss58,
                    nonce_ns=next_nonce(),
                ),
                "body": body,
            }

        def run_phase(op: str, uids: tuple[str, str], version: str, seal, payload_fn) -> dict:
            sent_packets = {}
            for uid in uids:
                req_body = dict(contract=spec, uid=uid, version=version, seal=seal)
                sent_packets[uid] = sign_pkt(
                    vkey, registry[uid], stransport.BASE + op, req_body
                )
            replies = {}
            for uid in uids:
                req = sent_packets[uid]
                payload = payload_fn(uid)
                res_body = dict(
                    request_hash=digest(req),
                    scope=scope,
                    uid=uid,
                    version=version,
                    result=payload,
                )
                res = sign_pkt(
                    mkeys[uid], issuer, stransport.BASE + op + "/result", res_body
                )
                log.append(
                    dict(
                        op=op,
                        uid=uid,
                        version=version,
                        request=req,
                        response=res,
                        elapsed_ms=0.1,
                    )
                )
                replies[uid] = payload
            return replies

        reveals = {}
        for uid in ("1", "2"):
            strategy = adapter.strategies[int(uid) - 1]
            reports = stasks.investigate(adapter.task_id, strategy, seed, first)
            reveals[uid] = {"salt": secrets.token_hex(32), "reports": reports}

        commits = run_phase(
            "commit",
            ("1", "2"),
            first,
            None,
            lambda uid: {"commitment": stransport.commitment(scope, uid, reveals[uid])},
        )
        sealed = {
            uid: r.get("commitment") for uid, r in commits.items() if isinstance(r, dict)
        }
        run_phase("reveal", ("1", "2"), first, sealed, lambda uid: reveals[uid])
        run_phase(
            "audit",
            ("3", "4"),
            first,
            None,
            lambda uid: stasks.audit(adapter.task_id, spec["policies"][uid], first),
        )
        if len(versions) == 2:
            _, _, repair, _, _ = smarket.validate_round(
                spec, issuer, log, draws, initial=True
            )
            run_phase(
                "audit",
                ("3", "4"),
                "v2",
                repair,
                lambda uid: stasks.audit(adapter.task_id, spec["policies"][uid], "v2"),
            )

        result = smarket.settle(spec, issuer, log, draws)
        attestation = smarket.sign_statement(
            vkey,
            dict(
                order=spec["order"],
                result=digest(result),
                certificate=smarket.certificate_id(result),
            ),
        )
        receipt = dict(
            contract=spec,
            validator=issuer,
            transcript=log,
            draw_openings=draws,
            result=result,
            attestation=attestation,
            simulation=True,
        )
        smarket.verify_market(receipt)

    all_diffs = []
    for i, row in enumerate(rows):
        if v1_bits[i] != truth_bits[i] or v2_bits[i] != truth_bits[i]:
            all_diffs.append(
                {
                    "id": row["id"],
                    "root_cause": adapter.root_cause(row),
                    "v1_verdict": bool(v1_bits[i]),
                    "v2_verdict": bool(v2_bits[i]),
                    "truth_verdict": bool(truth_bits[i]),
                    "fields": row["input"],
                }
            )

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 1)
    return {
        "spec_id": adapter.raw["id"],
        "spec_digest": adapter.spec_digest,
        "title": adapter.raw["title"],
        "record_count": len(rows),
        "versions": versions,
        "changes": [v["changes"] for v in result["versions"].values()],
        "recomputed": [v["recomputed"] for v in result["versions"].values()],
        "root_causes_found": list(result["versions"][first]["unresolved"]),
        "roots_declared": list(adapter.roots),
        "winners": result["winners"],
        "simulated_points": {u: val / 100.0 for u, val in result["paid"].items()},
        "refund": result["refund"] / 100.0,
        "proposed_weights": {
            u: round(w, 6) for u, w in result["proposed_weights"].items()
        },
        "certificate_status": "issued_at_snapshot"
        if result["certificate"]
        else "withheld",
        "certificate_id": smarket.certificate_id(result),
        "verified_exchanges": sum(t["response"] is not None for t in log),
        "claims": [
            {**c, "actor": ACTORS.get(int(c["uid"]), f"UID {c['uid']}")}
            for c in result["claims"]
        ],
        "methods": list(adapter.methods),
        "strategies": list(adapter.strategies),
        "diff_rows": all_diffs[:MAX_SPEC_DIFF_ROWS],
        "total_diff_rows": len(all_diffs),
        "elapsed_ms": elapsed_ms,
        "simulation": True,
        "real_tokens": False,
    }


def _run_live_subnet(task: str, seed: int, strategies: dict | None = None) -> dict:
    from subnet import market as smarket
    from subnet import tasks as stasks
    from subnet import transport as stransport

    if task not in stasks.TASKS:
        raise ValueError(f"Unsupported subnet task: {task}")
    if type(seed) is not int or not 0 <= seed < 1000:
        raise ValueError("Seed must be an integer between 0 and 999.")

    t0 = time.monotonic()
    vkey = stransport.fresh_key()
    with _SUBNET_LOCK:
        with stransport.pool(vkey.ss58_address, strategies=strategies) as peers:
            receipt = smarket.run_market(vkey, peers, task, seed=seed)
            summary = _summarize_subnet_receipt(receipt, peers, time.monotonic() - t0)
        _LAST_SUBNET_RUNS[task] = summary
    return summary


def _read_json_file(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _render_index(lang: str) -> bytes:
    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    if lang == "en":
        for src, dst in _INDEX_EN_REPLACEMENTS:
            html = html.replace(src, dst)
        html = html.replace(
            'class="lang-btn" data-lang-btn="en"',
            'class="lang-btn active" data-lang-btn="en"',
        )
    return html.encode("utf-8")


def _render_badge_svg(case_key: str) -> bytes | None:
    """Render a crisp Swiss-minimalism embeddable SVG badge for audited cases."""
    key_map = {
        "infra": "infra",
        "inference-deadline": "infra",
        "math": "math",
        "vsr-math500": "math",
        "retrieval": "retrieval",
        "retrieval-at-2": "retrieval",
    }
    norm = key_map.get(case_key.strip().lower())
    if not norm:
        return None
    sub = _load_subnet_summary() or {}
    c = (sub.get("cases") or {}).get(norm)
    if not c:
        return None
    offer = c.get("offer") or {}
    chain = c.get("chain") or {}
    v2 = (c.get("versions") or {}).get("v2") or {}
    netuid = chain.get("netuid", "?")
    covered = v2.get("covered", offer.get("rows", 0))
    task = offer.get("task", norm)
    left = _html.escape(f"Benchmark Bounty · {task}")
    right = _html.escape(f"v2 Scoped · {covered} rows · Devnet #{netuid}")
    left_w = max(180, int(len(left) * 6.8 + 28))
    right_w = max(198, int(len(right) * 6.7 + 28))
    total_w = left_w + right_w
    left_x = left_w / 2
    right_x = left_w + right_w / 2
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="24" '
        f'viewBox="0 0 {total_w} 24" role="img" aria-label="{left}: {right}">'
        f'<rect width="{total_w}" height="24" rx="3" fill="#0B0F17"/>'
        f'<rect x="{left_w}" width="{right_w}" height="24" rx="3" fill="#4D7CFF"/>'
        f'<rect x="{left_w}" width="4" height="24" fill="#4D7CFF"/>'
        f'<rect width="{total_w - 1}" height="23" x="0.5" y="0.5" rx="2.5" '
        f'fill="none" stroke="#283344"/>'
        f'<g font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
        f'font-size="10.5" font-weight="700" text-anchor="middle">'
        f'<text x="{left_x:.1f}" y="15.5" fill="#F8FAFC">{left}</text>'
        f'<text x="{right_x:.1f}" y="15.5" fill="#F8FAFC">{right}</text>'
        f'</g></svg>'
    )
    return svg.encode("utf-8")


def _load_protocol_summary() -> dict:
    """Read-only hackathon protocol & archived devnet evidence summary."""
    econ = _read_json_file(EVIDENCE_DIR / "economy" / "summary.json") or {}
    utility = _read_json_file(EVIDENCE_DIR / "utility" / "report.json") or {}
    comm_issue = _read_json_file(EVIDENCE_DIR / "community" / "at-issuance.json") or {}
    comm_after = _read_json_file(EVIDENCE_DIR / "community" / "after-notice.json") or {}
    sub = _load_subnet_summary() or {}
    holdout = _read_json_file(EVIDENCE_DIR / "vsr" / "holdout.json") or {}

    win = econ.get("window") or {}
    win_chain = win.get("chain") or {}
    win_epoch = win.get("captured_epoch") or {}
    infra = sub.get("infra") or {}
    infra_p = infra.get("primary") or {}
    infra_rr = (infra_p.get("schedules") or {}).get("round_robin") or {}
    infra_se = (infra_p.get("schedules") or {}).get("serial") or {}
    math_case = (sub.get("cases") or {}).get("math") or {}
    math_v1 = (math_case.get("versions") or {}).get("v1") or {}
    math_v2 = (math_case.get("versions") or {}).get("v2") or {}

    in_scope = int(math_v1.get("covered") or 0)
    v1_pos = int(math_v1.get("original_positive") or 0)
    v2_pos = int(math_v2.get("reviewed_positive") or 0)
    v1_rate = round(100.0 * v1_pos / in_scope, 2) if in_scope else 0.0
    v2_rate = round(100.0 * v2_pos / in_scope, 2) if in_scope else 0.0

    primary_load = str(utility.get("primary_load", 8))
    control_load = str(utility.get("control_load", 2))
    l8 = (utility.get("by_load") or {}).get(primary_load) or {}
    l2 = (utility.get("by_load") or {}).get(control_load) or {}
    l8_pol = l8.get("policies") or {}
    l2_pol = l2.get("policies") or {}

    releases_out = []
    for task_key in ("inference-deadline", "vsr-math500", "retrieval-at-2"):
        iss_v2 = ((comm_issue.get("releases") or {}).get(task_key) or {}).get("v2") or {}
        aft_v2 = ((comm_after.get("releases") or {}).get(task_key) or {}).get("v2") or {}
        if iss_v2 or aft_v2:
            releases_out.append(
                {
                    "task": task_key,
                    "status_at_issuance": iss_v2.get("status", "unknown"),
                    "teams_at_issuance": int(iss_v2.get("teams") or 0),
                    "status_after_notice": aft_v2.get("status", "unknown"),
                    "teams_after_notice": int(aft_v2.get("teams") or 0),
                    "withdrawn_count": len(aft_v2.get("withdrawn") or []),
                    "required_teams": int(
                        iss_v2.get("required_teams")
                        or comm_issue.get("required_teams")
                        or 2
                    ),
                }
            )

    stages = [
        {
            "index": 1,
            "id": "publish",
            "title_zh": "发布契约",
            "title_en": "Publish",
            "subtitle_zh": "锁定任务快照、评分口径与模拟预算",
            "subtitle_en": "Freeze dataset digest, grader spec & escrow budget",
            "detail_zh": "赞助方声明评测目标（如 32 token 时限或精确有理数等价）、冻结数据 SHA-256 摘要与初始模拟积分预算（100 pts），开放给 4 个独立矿工进程认领。",
            "detail_en": "Sponsor pins the contract definition (e.g., 32-token deadline or exact rational equivalence), dataset SHA-256 digest, and simulated escrow budget (100 pts) before opening the bounty.",
            "guarantee_zh": "数据快照与判定规则不可事后偷换",
            "guarantee_en": "Immutable dataset & grader hash binding",
            "artifact": "bounty/protocol.py · evidence/infra/localnet.json",
            "badge_zh": "契约冻结",
            "badge_en": "Contract Frozen",
        },
        {
            "index": 2,
            "id": "commit-reveal",
            "title_zh": "提交-揭示挑战",
            "title_en": "Commit-Reveal Challenge",
            "subtitle_zh": "防抄袭抢跑的 SR25519 签名举证",
            "subtitle_en": "Signed anti-frontrunning counterexample submissions",
            "detail_zh": "挑战矿工先对反例承诺哈希（Commit），在锁定阶段结束后再揭示样本与签名证明（Reveal），避免同轮矿工抄袭有效反例并确保可复现溯源。",
            "detail_en": "Challenge miners commit hashes before revealing counterexamples with SR25519 signatures, preventing copycat front-running within the same round and preserving reproducible provenance.",
            "guarantee_zh": "双向 SR25519 签名 · 先承诺后揭示",
            "guarantee_en": "Mutual SR25519 auth · Commit before reveal",
            "artifact": "subnet/transport.py · evidence/demo/replay.json",
            "badge_zh": "防抢跑举证",
            "badge_en": "Anti-Frontrun",
        },
        {
            "index": 3,
            "id": "dual-audit-v1",
            "title_zh": "双路全审 v1",
            "title_en": "Dual Audit v1",
            "subtitle_zh": "两名独立审计者全量复核 · 同价无偏",
            "subtitle_en": "Two independent full audits · equal fee per verdict",
            "detail_zh": "验证者复算反例后，由两名未参与挑战的独立审计者全量核对 v1 全部样本。发现问题与确认无误支付完全相同报酬（每版 7.5 pts），避免偏向性激励。",
            "detail_en": "Two non-challenging auditors independently check 100% of v1 rows. Finding a defect and confirming agreement pay the exact same fee (7.5 pts/version) to remove verdict bias.",
            "guarantee_zh": "禁止自审 · 100% 覆盖 · 同价无偏",
            "guarantee_en": "No self-audit · 100% coverage · Flat fee",
            "artifact": "evidence/settlement/v1.json · evidence/infra/rows.json",
            "badge_zh": "同价双审",
            "badge_en": "Bias-Free Dual Audit",
        },
        {
            "index": 4,
            "id": "repair-audit-v2",
            "title_zh": "修复与重审 v2",
            "title_en": "Repair & Audit v2",
            "subtitle_zh": "禁止继承旧结论，v2 从零双审",
            "subtitle_en": "Zero carryover; full v2 re-audit from scratch",
            "detail_zh": "v1 确认缺陷后禁止发证，只能发布修复版 v2。规则禁止沿用 v1 审计标签，必须重新由验证者重算并由双审计者从零复核至未解决根因为 0。",
            "detail_en": "Defective v1 releases cannot be certified. After patching to v2, carryover is forbidden: the validator recomputes and two auditors re-verify every row until open root causes reach zero.",
            "guarantee_zh": "根因清零门禁 · 独立从零重审",
            "guarantee_en": "Zero-defect gate · Fresh full re-audit",
            "artifact": "evidence/settlement/v2.json · evidence/vsr/holdout.json",
            "badge_zh": "从零复审",
            "badge_en": "Fresh Re-Audit",
        },
        {
            "index": 5,
            "id": "settle",
            "title_zh": "按根因结算",
            "title_en": "Settle",
            "subtitle_zh": "唯一根因去重分账 & 签发可撤销凭证",
            "subtitle_en": "Deduplicated root payout & revocable certificate",
            "detail_zh": "赏金按唯一根因发放：单根因首发现独得 70 pts（同位命中 35/35），双根因各得 35 pts；重复提交计 0。仅当未解决根因清零后签发限定范围、可撤销凭证。",
            "detail_en": "Bounties pay once per unique root cause (70 pts first finder, 35/35 tied or dual-root; duplicates earn 0). A scoped, revocable certificate is issued only after unresolved defects drop to zero.",
            "guarantee_zh": "根因去重防刷单 · 凭证可撤销保留账本",
            "guarantee_en": "Per-root dedup · Revocable cert with immutable ledger",
            "artifact": "bounty/ledger/rewards.py · evidence/settlement/revoked.json",
            "badge_zh": "去重结算",
            "badge_en": "Dedup Settlement",
        },
        {
            "index": 6,
            "id": "onchain-yuma",
            "title_zh": "链上承诺与 Yuma",
            "title_en": "On-Chain Commitment & Yuma",
            "subtitle_zh": "本地开发链摘要锚定与 Yuma 权重读回",
            "subtitle_en": "Archived local devnet commitment & Yuma readback",
            "detail_zh": "结算摘要以 BLAKE2b 锚定至本地 Bittensor 开发链并提交权重，随后读回 finalized 区块的 Yuma incentive 与 emission 分配。注意：以下全部为归档本地开发链，非主网/真实 TAO。",
            "detail_en": "Settlement digests are anchored via BLAKE2b commitments and weights submitted on a local Bittensor devnet, then verified from finalized Yuma incentive readbacks. Archived local devnet only — not mainnet or real TAO.",
            "guarantee_zh": "可独立重算的 finalized 链上读回",
            "guarantee_en": "Independently auditable finalized devnet readback",
            "artifact": "evidence/economy/window.json · evidence/subnet/localnet.json",
            "badge_zh": "归档开发链",
            "badge_en": "Archived Devnet",
        },
    ]

    provenance = []
    tier_map = {
        "infra": ("A100 Lab + Local Devnet", "A100 实测 + 本地开发链"),
        "math": ("Public Archive + Local Devnet", "公开档案 + 本地开发链"),
        "retrieval": ("Synthetic Fixture + Local Devnet", "合成双根因 + 本地开发链"),
    }
    for k in ("infra", "math", "retrieval"):
        c = (sub.get("cases") or {}).get(k)
        if not c:
            continue
        offer = c.get("offer") or {}
        chain = c.get("chain") or {}
        tier_en, tier_zh = tier_map[k]
        provenance.append(
            {
                "key": k,
                "task": offer.get("task", k),
                "netuid": chain.get("netuid"),
                "instance": chain.get("instance"),
                "yuma_block": chain.get("yuma_block"),
                "issuer": offer.get("issuer", ""),
                "issuer_short": _short_key(offer.get("issuer", "")),
                "certificate": offer.get("certificate", ""),
                "commitment_blake2b": chain.get("commitment_blake2b", ""),
                "block_hash": chain.get("block_hash", ""),
                "receipt": c.get("receipt", ""),
                "receipt_sha256": c.get("receipt_sha256", ""),
                "rows": offer.get("rows", 0),
                "tier_en": tier_en,
                "tier_zh": tier_zh,
                "badge_url": f"/badge/{k}.svg",
                "real_tokens": bool(chain.get("real_tokens", False)),
            }
        )

    return {
        "schema": "benchmark-bounty/protocol-summary/v1",
        "context": "archived_devnet_simulated_points",
        "real_tokens": False,
        "mainnet_deployed": False,
        "distinct_operators_proven": bool(
            comm_issue.get("distinct_operators_proven", False)
        ),
        "field_utility": utility.get("field_utility"),
        "stages": stages,
        "pooled_yuma": {
            "netuid": win_chain.get("netuid", 8),
            "instance": win_chain.get("instance", "B"),
            "weights_block": win_chain.get("weights_block"),
            "commitment_block": win_chain.get("commitment_block"),
            "yuma_block": win_chain.get("yuma_block"),
            "captured_at": win_chain.get("captured_at"),
            "captured_hash": win_chain.get("captured_hash", ""),
            "commitment_blake2b": win_chain.get("commitment_blake2b", ""),
            "incentive_raw": win_chain.get("incentive", []),
            "weights": win.get("weights") or {},
            "miner_incentive": win_epoch.get("miner_incentive") or {},
            "miner_points": win.get("miner_points") or {},
            "initial_audit_budget": win.get("initial_audit_budget", 100.0),
            "sales_points": win.get("sales_points", 0.0),
            "creator_points": win.get("creator_points", 0.0),
            "review_cost": win.get("review_cost", 0.0),
            "metered_runs": win.get("metered_runs", 0),
            "replays_not_charged": win.get("replays_not_charged", 0),
            "real_tokens": bool(win.get("real_tokens", False)),
            "demand_observed_in_market": bool(
                econ.get("demand_observed_in_market", False)
            ),
            "receipt": win.get("receipt", "evidence/economy/window.json"),
        },
        "infra_flip": {
            "model": infra.get("model", "Qwen3-8B"),
            "device": infra.get("device", "NVIDIA A100-PCIE-40GB"),
            "prefix_tokens": infra.get("prefix_tokens", 32),
            "deadline_us": infra_p.get("deadline_us", 0),
            "paired_requests": infra.get("paired_requests", 64),
            "total_rows": int(infra.get("paired_requests", 64)) * 2,
            "differences": infra_p.get("differences", 0),
            "reversed_releases": infra_p.get("reversed_releases", 0),
            "round_robin_started": infra_rr.get("started", 0),
            "round_robin_completed": infra_rr.get("completed", 0),
            "serial_started": infra_se.get("started", 0),
            "serial_completed": infra_se.get("completed", 0),
            "receipt": "evidence/infra/localnet.json",
        },
        "math_fix": {
            "in_scope": in_scope,
            "v1_positive": v1_pos,
            "v2_positive": v2_pos,
            "v1_changes": int(math_v1.get("changes") or 0),
            "v2_changes": int(math_v2.get("changes") or 0),
            "v1_rate": v1_rate,
            "v2_rate": v2_rate,
            "delta_pp": round(v2_rate - v1_rate, 2),
            "receipt": "evidence/subnet/localnet.json",
            "holdout": {
                "model": holdout.get("model", "Qwen3-8B"),
                "input_count": holdout.get("input_count", 256),
                "denominator": holdout.get("denominator", 176),
                "lexical": (holdout.get("score") or {}).get("lexical", 0),
                "exact": (holdout.get("score") or {}).get("exact", 0),
                "newly_accepted": holdout.get("newly_accepted", 0),
                "newly_rejected": holdout.get("newly_rejected", 0),
                "receipt": "evidence/vsr/holdout.json",
            },
        },
        "utility_delivery": {
            "model": utility.get("model", "Qwen3-8B"),
            "device": utility.get("device", "NVIDIA A100-PCIE-40GB"),
            "prefix": utility.get("prefix", 32),
            "deadline_us": utility.get("deadline_us", 0),
            "primary_load": int(primary_load),
            "control_load": int(control_load),
            "measurements": utility.get("measurements", 0),
            "load8_requests": l8.get("requests", 0),
            "load8_rr_complete": (l8_pol.get("round_robin") or {}).get("complete", 0),
            "load8_serial_complete": (l8_pol.get("serial") or {}).get("complete", 0),
            "load8_completed_delta": l8.get("completed_delta", 0),
            "load8_first_token_delta": l8.get("first_token_delta", 0),
            "paired_completion_deltas": l8.get("paired_completion_deltas", []),
            "load2_rr_complete": (l2_pol.get("round_robin") or {}).get("complete", 0),
            "load2_serial_complete": (l2_pol.get("serial") or {}).get("complete", 0),
            "load2_delta": l2.get("completed_delta", 0),
            "lab_only": bool(utility.get("lab_only", True)),
            "field_utility": utility.get("field_utility"),
            "affects_payout": bool(utility.get("affects_payout", False)),
            "receipt": "evidence/utility/report.json",
        },
        "buyer_quorum": {
            "sponsor_approved_buyer_keys": win.get("sponsor_approved_buyer_keys", 0),
            "distinct_buyer_keys": win.get("distinct_buyer_keys", 0),
            "min_buyers": win.get("min_buyers", 5),
            "required_teams": int(comm_issue.get("required_teams") or 2),
            "distinct_operators_proven": bool(
                comm_issue.get("distinct_operators_proven", False)
            ),
            "single_validator_per_subnet": bool(
                comm_issue.get("single_validator_per_subnet", True)
            ),
            "releases": releases_out,
            "receipts": [
                "evidence/economy/summary.json",
                "evidence/community/at-issuance.json",
                "evidence/community/after-notice.json",
            ],
        },
        "provenance": provenance,
        "repro_commands": [
            {
                "id": "demo",
                "cmd": "make demo",
                "label_zh": "启动全新本地 4+1 子网竞标",
                "label_en": "Run a fresh local 4+1 subnet competition",
                "note_zh": "CPU 可跑 · 无需钱包或链节点",
                "note_en": "CPU-only · no wallet or chain node required",
            },
            {
                "id": "replay",
                "cmd": "make replay",
                "label_zh": "回放已签名示例（不启矿工）",
                "label_en": "Replay the signed example without starting miners",
                "note_zh": "核对历史签名与根因判定",
                "note_en": "Verifies archived signatures & root-cause verdicts",
            },
            {
                "id": "check",
                "cmd": "make check",
                "label_zh": "核验证据、文档链接与全套测试",
                "label_en": "Verify archived evidence, links & full pytest suite",
                "note_zh": "提交前完整一致性校验",
                "note_en": "Full integrity & regression verification",
            },
        ],
    }


def build_bootstrap(db: Store) -> dict:
    spec = vsr.contract()
    v1_rows = vsr.inspect(spec, "v1")
    analysis = vsr.summary(spec)
    m266 = [
        {
            "id": f"M266.{i:02d}",
            "line": v1_rows[f"M266.{i:02d}"]["line"],
            "answer": v1_rows[f"M266.{i:02d}"]["answer"],
            "reference": v1_rows[f"M266.{i:02d}"]["reference"],
            "accepted": v1_rows[f"M266.{i:02d}"]["accepted"],
            "expected": v1_rows[f"M266.{i:02d}"]["expected"],
            "sha256": v1_rows[f"M266.{i:02d}"]["sha256"],
        }
        for i in range(16)
    ]
    orders = _list_orders(db)
    featured_exists = any(o["id"] == FEATURED_ORDER_ID for o in orders)
    experiments = {
        "archive": json.loads((VSR_EVIDENCE / "archive.json").read_text()),
    }
    if (VSR_EVIDENCE / "holdout.json").is_file():
        experiments["holdout"] = json.loads((VSR_EVIDENCE / "holdout.json").read_text())

    subnet_summary = _load_subnet_summary()
    return {
        "sdk_version": _sdk_version(),
        "actors": {str(k): v for k, v in ACTORS.items()},
        "featured_order_id": FEATURED_ORDER_ID if featured_exists else None,
        "orders": orders[:20],
        "m266_samples": m266,
        "vsr_summary": {
            "total": analysis["total"],
            "in_scope": len(v1_rows),
            "excluded_ref": analysis.get("excluded_reference", 2128),
            "excluded_ans": analysis.get("excluded_answer", 163),
            "problems": analysis["problems"],
            "affected_problems": len(analysis["affected"]),
            "original": analysis["original"],
            "corrected": analysis["corrected"],
            "false_negative": analysis["false_negative"],
            "false_positive": analysis["false_positive"],
            "by_form": analysis["by_form"],
            "problem_table": _vsr_problem_table(spec, analysis),
        },
        "cases": json.loads((EVIDENCE_DIR / "cases.json").read_text()),
        "hkust": json.loads((EVIDENCE_DIR / "results.json").read_text())["hkust"],
        "experiments": experiments,
        "miners": list(competition.MINERS),
        "sources": vsr_data.SOURCES,
        "last_subnet_runs": _LAST_SUBNET_RUNS,
        "localnet_proofs": _discover_localnet_proofs(),
        "subnet_summary": subnet_summary,
        "discovery_matrix": _build_discovery_matrix(subnet_summary),
        "protocol_summary": _load_protocol_summary(),
    }


def make_handler(db: Store):
    spec = vsr.contract()

    class DeskHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def _send_json(self, code: int, payload: dict):
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_bytes(
            self, code: int, data: bytes, content_type: str, disposition: str | None = None
        ):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            if disposition:
                self.send_header("Content-Disposition", disposition)
            self.end_headers()
            self.wfile.write(data)

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > MAX_BODY_BYTES:
                raise ValueError("Request body exceeds 64 KB limit or is invalid.")
            if length == 0:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

        def do_GET(self):
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)
            try:
                if path == "/_stcore/health" or path == "/health":
                    self._send_bytes(200, b"ok", "text/plain; charset=utf-8")
                    return
                if path == "/favicon.ico":
                    self._send_bytes(204, b"", "image/x-icon")
                    return
                if path == "/" or path == "/index.html":
                    raw_lang = (qs.get("lang") or ["zh"])[0].strip().lower()
                    lang = "en" if raw_lang == "en" else "zh"
                    self._send_bytes(
                        200,
                        _render_index(lang),
                        "text/html; charset=utf-8",
                    )
                    return
                if path == "/assets/app.css":
                    self._send_bytes(
                        200,
                        (WEB_DIR / "app.css").read_bytes(),
                        "text/css; charset=utf-8",
                    )
                    return
                if path == "/assets/app.js":
                    self._send_bytes(
                        200,
                        (WEB_DIR / "app.js").read_bytes(),
                        "application/javascript; charset=utf-8",
                    )
                    return
                if path == "/api/bootstrap":
                    self._send_json(200, build_bootstrap(db))
                    return
                if path == "/api/protocol":
                    self._send_json(200, _load_protocol_summary())
                    return
                if path == "/api/security":
                    raw = _security_report_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(raw)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(raw)
                    return
                if path == "/api/specs":
                    self._send_json(200, _load_specs_catalog())
                    return
                if path.startswith("/badge/") and path.endswith(".svg"):
                    case_key = path[len("/badge/") : -len(".svg")]
                    svg = _render_badge_svg(case_key)
                    if svg is None:
                        self._send_json(404, {"error": f"Unknown badge case: {case_key}"})
                        return
                    self._send_bytes(200, svg, "image/svg+xml; charset=utf-8")
                    return
                if path == "/api/infra/rows":
                    self._send_json(200, {"rows": _load_infra_rows()})
                    return
                if path == "/api/vsr/differences.csv":
                    csv_data = vsr.differences_csv(spec).encode("utf-8")
                    self._send_bytes(
                        200,
                        csv_data,
                        "text/csv; charset=utf-8",
                        'attachment; filename="vsr-differences.csv"',
                    )
                    return
                if path == "/api/vsr/row":
                    rid = (qs.get("id") or [""])[0].strip()
                    v1_rows = vsr.inspect(spec, "v1")
                    if rid not in v1_rows:
                        self._send_json(404, {"error": f"未找到记录 {rid}"})
                        return
                    r = v1_rows[rid]
                    self._send_json(
                        200,
                        {
                            "id": r["id"],
                            "line": r["line"],
                            "problem_id": r["problem_id"],
                            "prompt": PROMPTS.get(r["id"][:4], r["problem_id"]),
                            "prompt_en": PROMPTS_EN.get(r["id"][:4], r["problem_id"]),
                            "answer": r["answer"],
                            "reference": r["reference"],
                            "accepted": r["accepted"],
                            "expected": r["expected"],
                            "mismatch": r["mismatch"],
                            "form": vsr.class_of(r) if r["mismatch"] else "exact",
                            "sha256": r["sha256"],
                        },
                    )
                    return
                if path == "/api/vsr/search":
                    q = (qs.get("q") or [""])[0].strip().lower()
                    only_diff = (qs.get("diff") or ["0"])[0] == "1"
                    v1_rows = vsr.inspect(spec, "v1")
                    matches = []
                    for r in v1_rows.values():
                        if only_diff and not r["mismatch"]:
                            continue
                        if (
                            not q
                            or q in r["id"].lower()
                            or q in r["problem_id"].lower()
                            or q in r["answer"].lower()
                            or q in r["reference"].lower()
                        ):
                            matches.append(
                                {
                                    "id": r["id"],
                                    "line": r["line"],
                                    "problem_id": r["problem_id"],
                                    "answer": r["answer"],
                                    "reference": r["reference"],
                                    "accepted": r["accepted"],
                                    "expected": r["expected"],
                                    "mismatch": r["mismatch"],
                                    "form": vsr.class_of(r) if r["mismatch"] else None,
                                    "sha256": r["sha256"],
                                }
                            )
                            if len(matches) >= 100:
                                break
                    self._send_json(200, {"rows": matches})
                    return
                if path == "/api/arena/preview":
                    left = (qs.get("left") or ["random"])[0]
                    right = (qs.get("right") or ["round_robin"])[0]
                    seed = int((qs.get("seed") or ["0"])[0])
                    turns = competition.proposals(left, right, seed)
                    v1_rows = vsr.inspect(spec, "v1")
                    enriched = []
                    for idx, (uid, case) in enumerate(turns, 1):
                        r = v1_rows[case]
                        enriched.append(
                            {
                                "turn": idx,
                                "uid": uid,
                                "actor": ACTORS[uid],
                                "case": case,
                                "answer": r["answer"],
                                "reference": r["reference"],
                                "problem_id": r["problem_id"],
                                "line": r["line"],
                            }
                        )
                    self._send_json(
                        200,
                        {
                            "left": left,
                            "right": right,
                            "seed": seed,
                            "first_mover": ACTORS[turns[0][0]],
                            "turns": enriched,
                        },
                    )
                    return
                if path.startswith("/api/orders/"):
                    parts = [p for p in path.split("/") if p]
                    if len(parts) == 3:
                        oid = parts[2]
                        order = db.read(oid)
                        if not order:
                            self._send_json(404, {"error": "订单不存在。"})
                            return
                        self._send_json(200, _enrich_order(order))
                        return
                    if len(parts) == 4 and parts[3] == "export":
                        oid = parts[2]
                        order = db.read(oid)
                        if not order:
                            self._send_json(404, {"error": "订单不存在。"})
                            return
                        raw = json.dumps(
                            report(order), indent=2, ensure_ascii=False
                        ).encode("utf-8")
                        self._send_bytes(
                            200,
                            raw,
                            "application/json; charset=utf-8",
                            f'attachment; filename="bounty-{oid[:8]}.json"',
                        )
                        return
                self._send_json(404, {"error": "Not found"})
            except (ValueError, KeyError, TypeError) as exc:
                self._send_json(400, {"error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})

        def do_POST(self):
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                body = self._read_json()
                if path == "/api/orders":
                    name = str(body.get("name", "MATH-500 · VSR"))
                    budget = int(body.get("budget", 100))
                    version = str(body.get("version", "v1"))
                    dataset = str(body.get("dataset", vsr.DATASET))
                    order = db.create(name, budget, version, dataset)
                    self._send_json(200, _enrich_order(order))
                    return
                if path == "/api/orders/replay":
                    order = vsr_trial.execute(db)
                    self._send_json(200, _enrich_order(order))
                    return
                if path == "/api/arena/run":
                    left = str(body.get("left", "random"))
                    right = str(body.get("right", "round_robin"))
                    seed = int(body.get("seed", 0))
                    order = competition.compete(db, left, right, seed)
                    self._send_json(200, _enrich_order(order))
                    return
                if path == "/api/subnet/run":
                    task = str(body.get("task", "retrieval-at-2"))
                    seed = int(body.get("seed", 0))
                    strategies = body.get("strategies")
                    summary = _run_live_subnet(task, seed, strategies)
                    self._send_json(200, summary)
                    return
                if path == "/api/specs/seal":
                    if "spec" not in body:
                        raise ValueError("Missing required field 'spec'.")
                    self._send_json(200, _seal_spec_payload(body["spec"]))
                    return
                if path == "/api/specs/run":
                    if "spec" not in body:
                        raise ValueError("Missing required field 'spec'.")
                    seed = body.get("seed", 0)
                    self._send_json(200, _run_declarative_spec(body["spec"], seed))
                    return
                if path.startswith("/api/orders/") and path.endswith("/action"):
                    parts = [p for p in path.split("/") if p]
                    oid = parts[2]
                    revision = int(body["revision"])
                    action = str(body["action"])
                    kwargs = {}
                    if "buyer" in body:
                        kwargs["buyer"] = body["buyer"]
                    if body.get("uid") is not None:
                        kwargs["uid"] = int(body["uid"])
                    if body.get("case") is not None:
                        kwargs["case"] = str(body["case"])
                    if body.get("reason") is not None:
                        kwargs["reason"] = str(body["reason"])
                    order = db.update(oid, revision, action, **kwargs)
                    self._send_json(200, _enrich_order(order))
                    return
                self._send_json(404, {"error": "Not found"})
            except (ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
                self._send_json(400, {"error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})

    return DeskHandler


def serve(host: str = "127.0.0.1", port: int = 8519, db_path: str | None = None):
    db = Store(db_path)
    # Warm up VSR archive cache on startup for snappy stage interactions.
    vsr.inspect(vsr.contract(), "v1")
    server = ThreadingHTTPServer((host, port), make_handler(db))
    print(f"Benchmark Bounty Desk listening on http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main():
    parser = argparse.ArgumentParser(description="Benchmark Bounty local web console")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument(
        "--port", type=int, default=int(os.getenv("BENCHMARK_BOUNTY_PORT", "8519"))
    )
    parser.add_argument("--db", default=None)
    args = parser.parse_args()
    serve(args.host, args.port, args.db)


if __name__ == "__main__":
    main()
