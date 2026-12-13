"""Targon-inspired local web console and JSON API for Benchmark Bounty.

Serves the interactive frontend on 127.0.0.1:8519 backed directly by the existing
transactional ledger, VSR archive, miner arena and signed HTTP subnet.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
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
from bounty.protocol import ACTORS, ROOT, active

WEB_DIR = ROOT / "web"
EVIDENCE_DIR = ROOT / "evidence"
VSR_EVIDENCE = EVIDENCE_DIR / "vsr"
FEATURED_ORDER_ID = "9bc96353c9aa4aeb807b44e855816882"
MAX_BODY_BYTES = 64 * 1024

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

_SUBNET_LOCK = threading.Lock()
_LAST_SUBNET_RUNS: dict[str, dict] = {}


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
                raise ValueError("请求体过大或格式错误。")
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
                    self._send_bytes(
                        200,
                        (WEB_DIR / "index.html").read_bytes(),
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
