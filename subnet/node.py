"""Standalone multi-host TCP miner and validator daemons for BenchmarkBounty.

Reuses Bittensor v11 bidirectional signed HTTP authentication (`subnet.transport`)
and the sealed challenge / dual-audit / repair-gate / settlement protocol
(`subnet.market`) over real TCP HTTP(S) endpoints — with zero OS pipe discovery.

Exposes read-only `/healthz` metadata and Prometheus-format `/metrics` telemetry,
graceful SIGTERM/SIGINT shutdown, optional Testnet endpoint announcement & peer
discovery, and both single-shot and continuous epoch-loop (`--loop`) validator
operation.
"""

from __future__ import annotations

import argparse
import asyncio
import http.client
import json
import math
import os
import secrets
import signal
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import bittensor as bt

from bounty.protocol import canonical, digest
from subnet.market import (
    FrozenRound,
    certificate_id,
    settle,
    sign_statement,
    validate_round,
    verify_market,
)
from subnet.proof import FORMAT, verify_bundle
from subnet.tasks import (
    MATH,
    STRATEGIES,
    TASKS,
    audit,
    check_contract,
    contract,
    editions,
    investigate,
    require,
    valid_budget,
)
from subnet.testnet import (
    ENDPOINT_PROTOCOL,
    SLOT_TO_ROLE,
    TESTNET_NETWORK,
    announce_miner_endpoint,
    build_wallet,
    discover_testnet_peers,
    normalize_role,
    open_testnet_client,
    publish_testnet_result,
    publish_uid0_burn,
    resolve_testnet_endpoint,
)
from subnet.transport import (
    BASE,
    LIMIT_BYTES,
    commitment,
    envelope,
    fresh_key,
    receive,
)

MAX_ACTIVE_SCOPES = 512
DEFAULT_HTTP_TIMEOUT = 60.0


def _prom_escape(value: str) -> str:
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("\n", "\\n")
        .replace('"', '\\"')
    )


def _prom_labels(labels: dict[str, Any]) -> str:
    if not labels:
        return ""
    parts = [f'{k}="{_prom_escape(v)}"' for k, v in sorted(labels.items())]
    return "{" + ",".join(parts) + "}"


class NodeMetrics:
    """Thread-safe lightweight Prometheus metrics collector (zero external deps)."""

    def __init__(self, *, service: str, base_labels: dict[str, Any] | None = None):
        self.service = service
        self.base_labels = dict(base_labels or {})
        self.started_at = time.monotonic()
        self._lock = threading.Lock()
        self._counters: dict[tuple[str, tuple[tuple[str, str], ...]], float] = {}
        self._gauges: dict[tuple[str, tuple[tuple[str, str], ...]], float] = {}
        self._help: dict[str, tuple[str, str]] = {
            "bb_node_up": ("gauge", "Whether the BenchmarkBounty node process is up."),
            "bb_node_uptime_seconds": ("gauge", "Node process uptime in seconds."),
            "bb_http_requests_total": ("counter", "Total HTTP requests processed."),
            "bb_auth_failures_total": ("counter", "Total HTTP authentication failures."),
            "bb_rounds_completed_total": ("counter", "Total completed protocol rounds."),
            "bb_request_latency_seconds_sum": ("counter", "Cumulative request latency in seconds."),
            "bb_request_latency_seconds_count": ("counter", "Total timed requests."),
            "bb_validator_rounds_total": ("counter", "Total validator rounds executed."),
            "bb_validator_exchanges_total": ("counter", "Total validator peer RPC exchanges."),
            "bb_validator_weight_sets_total": ("counter", "Total Testnet weight-set submissions."),
            "bb_validator_last_weight_set_ok": ("gauge", "Status of last weight-set submission (1=ok, 0=error)."),
            "bb_validator_last_round_duration_seconds": ("gauge", "Duration of the most recent validator round."),
            "bb_validator_peer_latency_seconds_sum": ("counter", "Cumulative peer RPC latency in seconds."),
            "bb_validator_peer_latency_seconds_count": ("counter", "Total timed peer RPC calls."),
        }

    def inc(self, name: str, amount: float = 1.0, **labels: Any) -> None:
        key = (name, tuple(sorted((str(k), str(v)) for k, v in labels.items())))
        with self._lock:
            self._counters[key] = self._counters.get(key, 0.0) + amount

    def set_gauge(self, name: str, value: float, **labels: Any) -> None:
        key = (name, tuple(sorted((str(k), str(v)) for k, v in labels.items())))
        with self._lock:
            self._gauges[key] = float(value)

    def observe_latency(self, prefix: str, seconds: float, **labels: Any) -> None:
        self.inc(f"{prefix}_sum", max(0.0, float(seconds)), **labels)
        self.inc(f"{prefix}_count", 1.0, **labels)

    def counter_sum(self, name: str) -> int:
        with self._lock:
            return int(sum(v for (n, _), v in self._counters.items() if n == name))

    def uptime(self) -> float:
        return round(time.monotonic() - self.started_at, 3)

    def render_prometheus(self) -> str:
        lines: list[str] = []
        up_labels = {"service": self.service, **self.base_labels}
        lines.append("# HELP bb_node_up Whether the BenchmarkBounty node process is up.")
        lines.append("# TYPE bb_node_up gauge")
        lines.append(f"bb_node_up{_prom_labels(up_labels)} 1")

        lines.append("# HELP bb_node_uptime_seconds Node process uptime in seconds.")
        lines.append("# TYPE bb_node_uptime_seconds gauge")
        lines.append(
            f'bb_node_uptime_seconds{{service="{_prom_escape(self.service)}"}} {self.uptime():.3f}'
        )

        with self._lock:
            counters = dict(self._counters)
            gauges = dict(self._gauges)

        emitted: set[str] = {"bb_node_up", "bb_node_uptime_seconds"}
        for metric_map, default_type in ((counters, "counter"), (gauges, "gauge")):
            names = sorted({n for n, _ in metric_map})
            for name in names:
                if name not in emitted:
                    mtype, help_text = self._help.get(name, (default_type, name))
                    lines.append(f"# HELP {name} {help_text}")
                    lines.append(f"# TYPE {name} {mtype}")
                    emitted.add(name)
                rows = sorted(
                    (lbls, val) for (n, lbls), val in metric_map.items() if n == name
                )
                for lbls, val in rows:
                    label_dict = {"service": self.service, **dict(lbls)}
                    formatted = (
                        str(int(val))
                        if float(val).is_integer() and not name.endswith("_seconds") and not name.endswith("_sum")
                        else f"{val:.6f}"
                    )
                    lines.append(f"{name}{_prom_labels(label_dict)} {formatted}")
        return "\n".join(lines) + "\n"


class NodeParticipant:
    """Thread-safe standalone miner participant using Bittensor v11 signed HTTP auth."""

    def __init__(
        self,
        *,
        key: Any,
        role: str,
        task: str,
        name: str,
        slot: str | None = None,
        strategy: str | None = None,
        allowed_validator: str | None = None,
        metrics: NodeMetrics | None = None,
    ):
        require(task in TASKS, f"Unsupported task {task!r}")
        self.contract_role = normalize_role(role)
        self.role_label = "challenger" if self.contract_role == "challenge" else "auditor"
        self.task = task
        self.name = name.strip()
        require(1 <= len(self.name) <= 32, "Miner name must be 1 to 32 characters")
        if slot is not None:
            slot = str(slot)
            require(
                slot in SLOT_TO_ROLE and SLOT_TO_ROLE[slot] == self.contract_role,
                f"Slot {slot!r} does not match role {self.role_label!r}",
            )
        self.slot = slot
        if strategy is not None:
            require(
                self.contract_role == "challenge",
                "--strategy is only applicable to challenger miners",
            )
            require(
                strategy in STRATEGIES[task],
                f"Strategy {strategy!r} is not valid for task {task!r}; "
                f"expected one of {STRATEGIES[task]}",
            )
        self.strategy = strategy
        self.allowed_validator = allowed_validator
        self.key = key
        self.hotkey = key.ss58_address
        self.nonces = bt.http_auth.InMemoryNonceStore()
        self.pending: dict[str, dict[str, Any]] = {}
        self.pending_ts: dict[str, float] = {}
        self.reviewed: dict[str, str] = {}
        self.reviewed_ts: dict[str, float] = {}
        self.scope_validators: dict[str, str] = {}
        self._lock = threading.Lock()
        self.metrics = metrics or NodeMetrics(
            service="miner",
            base_labels={"role": self.role_label, "task": self.task, "name": self.name},
        )

    def _prune_stale(self, now: float, ttl: float = 300.0) -> None:
        for scope in [s for s, ts in self.pending_ts.items() if now - ts > ttl]:
            self.pending.pop(scope, None)
            self.pending_ts.pop(scope, None)
            self.scope_validators.pop(scope, None)
        for scope in [s for s, ts in self.reviewed_ts.items() if now - ts > ttl]:
            self.reviewed.pop(scope, None)
            self.reviewed_ts.pop(scope, None)
            self.scope_validators.pop(scope, None)

    def health_payload(self) -> dict[str, Any]:
        return dict(
            status="ok",
            service="benchmark-bounty-miner",
            name=self.name,
            role=self.role_label,
            contract_role=self.contract_role,
            slot=self.slot,
            hotkey=self.hotkey,
            task=self.task,
            protocol=BASE,
            protocol_version=ENDPOINT_PROTOCOL,
            uptime_seconds=self.metrics.uptime(),
            requests_total=self.metrics.counter_sum("bb_http_requests_total"),
            auth_failures_total=self.metrics.counter_sum("bb_auth_failures_total"),
            rounds_completed=self.metrics.counter_sum("bb_rounds_completed_total"),
        )

    def reply(self, op: str, packet: dict[str, Any]) -> dict[str, Any]:
        headers = packet.get("headers") or {}
        sender = headers.get("X-Bittensor-Hotkey")
        require(isinstance(sender, str) and bool(sender), "Missing sender hotkey")
        if self.allowed_validator is not None:
            require(sender == self.allowed_validator, "Unexpected validator hotkey")

        with self._lock:
            body = receive(packet, BASE + op, sender, self.hotkey, self.nonces)
            spec = body["contract"]
            task = check_contract(spec)
            require(task == self.task, f"Miner configured for {self.task}, got {task}")
            require(
                sender not in spec["registry"].values(),
                "Validator cannot also be a registered miner",
            )
            scope = digest(spec)
            uid = str(body["uid"])
            if self.slot is not None:
                require(uid == self.slot, "Assigned slot differs from miner slot")
            require(
                uid in spec["registry"] and spec["registry"][uid] == self.hotkey,
                "Identity does not match order",
            )
            require(
                spec["roles"][uid] == self.contract_role,
                "Assigned role does not match miner role",
            )

            method = spec["policies"].get(uid)
            v = body["version"]
            completed_round = False

            if op in ("commit", "reveal"):
                require(
                    v == spec["version_order"][0] and self.contract_role == "challenge",
                    "Invalid role or edition",
                )
                now = time.monotonic()
                self._prune_stale(now)
                if op == "commit":
                    require(scope not in self.pending, "Already committed")
                    require(
                        len(self.pending) < MAX_ACTIVE_SCOPES,
                        "Too many pending rounds",
                    )
                    default_strategy = STRATEGIES[task][int(uid) - 1]
                    strategy = self.strategy or default_strategy
                    reports = investigate(task, strategy, spec["seed"], v)
                    reveal = dict(salt=secrets.token_hex(32), reports=reports)
                    self.pending[scope] = reveal
                    self.pending_ts[scope] = now
                    self.scope_validators[scope] = sender
                    result: Any = {"commitment": commitment(scope, uid, reveal)}
                else:
                    require(scope in self.pending, "No earlier commitment")
                    require(
                        self.scope_validators.get(scope) == sender,
                        "Validator mismatch for pending commitment",
                    )
                    result = self.pending.pop(scope)
                    self.pending_ts.pop(scope, None)
                    self.scope_validators.pop(scope, None)
                    require(
                        body["seal"][uid] == commitment(scope, uid, result),
                        "Commitment not in the sealed round",
                    )
                    completed_round = True
            elif op == "audit":
                require(
                    self.contract_role == "audit" and v in spec["version_order"],
                    "Review role required",
                )
                now = time.monotonic()
                self._prune_stale(now)
                if v == spec["version_order"][0]:
                    require(
                        body["seal"] is None and scope not in self.reviewed,
                        "Review already issued",
                    )
                    require(
                        len(self.reviewed) < MAX_ACTIVE_SCOPES,
                        "Too many active review scopes",
                    )
                else:
                    repair = body["seal"]
                    require(
                        scope in self.reviewed
                        and self.scope_validators.get(scope) == sender
                        and isinstance(repair, dict)
                        and repair.get("prior", {}).get(uid) == self.reviewed[scope]
                        and repair.get("target") == spec["benchmark"]["graders"][v]
                        and repair.get("scope") == scope,
                        "Missing version-specific repair request",
                    )
                result = audit(task, method, v)
                require(
                    result["grade_sha256"] == spec["benchmark"]["graders"][v],
                    "Local edition mismatch",
                )
                if len(spec["version_order"]) == 2:
                    if v == "v1":
                        self.reviewed[scope] = digest(result)
                        self.reviewed_ts[scope] = now
                        self.scope_validators[scope] = sender
                    else:
                        self.reviewed.pop(scope, None)
                        self.reviewed_ts.pop(scope, None)
                        self.scope_validators.pop(scope, None)
                        completed_round = True
                else:
                    completed_round = True
            else:
                raise ValueError("Unknown operation")

            if completed_round:
                self.metrics.inc("bb_rounds_completed_total", task=self.task)

            response = dict(
                request_hash=digest(packet),
                scope=scope,
                uid=uid,
                version=v,
                result=result,
            )
            return envelope(self.key, sender, BASE + op + "/result", response)


class _ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def build_miner_server(
    host: str, port: int, participant: NodeParticipant
) -> ThreadingHTTPServer:
    """Create a TCP HTTP server hosting signed miner RPCs, `/healthz`, and `/metrics`."""
    require(type(port) is int and 0 <= port <= 65535, "Port must be in 0..65535")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def _send_bytes(
            self,
            status: int,
            payload: bytes,
            content_type: str,
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            self.send_response(status)
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:
            t0 = time.monotonic()
            path = urlsplit(self.path).path
            if path == "/healthz":
                data = canonical(participant.health_payload())
                self._send_bytes(200, data, "application/json; charset=utf-8")
                participant.metrics.inc(
                    "bb_http_requests_total", endpoint="healthz", status="ok"
                )
                participant.metrics.observe_latency(
                    "bb_request_latency_seconds", time.monotonic() - t0, endpoint="healthz"
                )
                return
            if path == "/metrics":
                text = participant.metrics.render_prometheus().encode("utf-8")
                self._send_bytes(
                    200, text, "text/plain; version=0.0.4; charset=utf-8"
                )
                participant.metrics.inc(
                    "bb_http_requests_total", endpoint="metrics", status="ok"
                )
                participant.metrics.observe_latency(
                    "bb_request_latency_seconds", time.monotonic() - t0, endpoint="metrics"
                )
                return
            self._send_bytes(
                404, b'{"error":"not found"}', "application/json; charset=utf-8"
            )
            participant.metrics.inc(
                "bb_http_requests_total", endpoint="unknown", status="not_found"
            )

        def do_POST(self) -> None:
            t0 = time.monotonic()
            path = urlsplit(self.path).path
            op = path[len(BASE) :] if path.startswith(BASE) else "unknown"
            try:
                n = int(self.headers.get("Content-Length", "0"))
                require(
                    0 < n <= LIMIT_BYTES
                    and path in (BASE + "commit", BASE + "reveal", BASE + "audit"),
                    "Bad message",
                )
                raw = self.rfile.read(n)
                require(len(raw) == n, "Truncated request body")
                body = json.loads(raw)
                require(canonical(body) == raw, "Noncanonical request body")
                headers = {
                    k: v
                    for k, v in self.headers.items()
                    if k.lower().startswith("x-bittensor-")
                }
                response = participant.reply(op, dict(headers=headers, body=body))
                data = canonical(response["body"])
                self._send_bytes(
                    200,
                    data,
                    "application/json",
                    extra_headers=response["headers"],
                )
                participant.metrics.inc(
                    "bb_http_requests_total", endpoint=op, status="ok"
                )
            except bt.http_auth.AuthError as exc:
                participant.metrics.inc(
                    "bb_auth_failures_total", reason=type(exc).__name__
                )
                participant.metrics.inc(
                    "bb_http_requests_total", endpoint=op, status="auth_error"
                )
                self.send_error(401, "Unauthorized signed task")
            except (ValueError, KeyError, TypeError, json.JSONDecodeError):
                participant.metrics.inc(
                    "bb_http_requests_total", endpoint=op, status="bad_request"
                )
                self.send_error(400, "Rejected signed task")
            except Exception:
                participant.metrics.inc(
                    "bb_http_requests_total", endpoint=op, status="error"
                )
                self.send_error(503, "Miner did not complete the task")
            finally:
                participant.metrics.observe_latency(
                    "bb_request_latency_seconds", time.monotonic() - t0, endpoint=op
                )

    return _ReusableThreadingHTTPServer((host, port), Handler)


def build_validator_metrics_server(
    host: str,
    port: int,
    *,
    hotkey: str,
    task: str,
    metrics: NodeMetrics,
) -> ThreadingHTTPServer:
    """Create a read-only `/healthz` and `/metrics` HTTP server for the validator daemon."""
    require(type(port) is int and 0 <= port <= 65535, "Port must be in 0..65535")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/healthz":
                payload = canonical(
                    dict(
                        status="ok",
                        service="benchmark-bounty-validator",
                        hotkey=hotkey,
                        task=task,
                        protocol=BASE,
                        protocol_version=ENDPOINT_PROTOCOL,
                        uptime_seconds=metrics.uptime(),
                        rounds_total=metrics.counter_sum("bb_validator_rounds_total"),
                    )
                )
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)
                return
            if path == "/metrics":
                payload = metrics.render_prometheus().encode("utf-8")
                self.send_response(200)
                self.send_header(
                    "Content-Type", "text/plain; version=0.0.4; charset=utf-8"
                )
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)
                return
            self.send_response(404)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(b'{"error":"not found"}')

    return _ReusableThreadingHTTPServer((host, port), Handler)


def _normalize_peer_url(entry: dict[str, Any]) -> str:
    if "url" in entry and entry["url"]:
        raw = str(entry["url"]).strip()
    elif "host" in entry and "port" in entry:
        scheme = str(entry.get("scheme", "http")).strip().lower()
        host = str(entry["host"]).strip()
        port = int(entry["port"])
        formatted_host = f"[{host}]" if ":" in host and not host.startswith("[") else host
        raw = f"{scheme}://{formatted_host}:{port}"
    else:
        raise ValueError("Peer entry must specify either 'url' or ('host' and 'port')")
    parts = urlsplit(raw)
    require(
        parts.scheme in ("http", "https") and bool(parts.hostname),
        f"Invalid peer endpoint URL {raw!r}",
    )
    port = parts.port or (443 if parts.scheme == "https" else 80)
    require(1 <= port <= 65535, f"Invalid peer port in {raw!r}")
    formatted_host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname
    return f"{parts.scheme}://{formatted_host}:{port}"


def load_peers_file(path: str | Path) -> dict[str, dict[str, Any]]:
    """Load and validate a 4-miner peer configuration JSON file.

    Accepts either a mapping keyed by slots `"1".."4"` or a list of 4 miner
    objects (each carrying `url` or `host`+`port`, `hotkey`, and optionally
    `slot` / `role`).
    """
    raw = json.loads(Path(path).read_bytes())
    peers: dict[str, dict[str, Any]] = {}

    if isinstance(raw, dict):
        # Support either top-level {"1": ...} or {"peers": {"1": ...}}
        mapping = raw.get("peers") if "peers" in raw and isinstance(raw["peers"], dict) else raw
        require(
            set(mapping) == set(SLOT_TO_ROLE),
            "peers.json must define exact slots '1', '2', '3', '4'",
        )
        for slot in ("1", "2", "3", "4"):
            item = mapping[slot]
            require(isinstance(item, dict), f"Peer slot {slot} must be a JSON object")
            if "role" in item and item["role"] is not None:
                require(
                    normalize_role(item["role"]) == SLOT_TO_ROLE[slot],
                    f"Peer slot {slot} role {item['role']!r} mismatches {SLOT_TO_ROLE[slot]!r}",
                )
            hotkey = item.get("hotkey")
            require(
                isinstance(hotkey, str) and bool(hotkey.strip()),
                f"Peer slot {slot} is missing 'hotkey'",
            )
            peers[slot] = dict(
                slot=slot,
                role=SLOT_TO_ROLE[slot],
                hotkey=hotkey.strip(),
                url=_normalize_peer_url(item),
                name=str(item.get("name", f"miner-{slot}")),
            )
    elif isinstance(raw, list):
        require(len(raw) == 4, "peers.json list must contain exactly 4 miners")
        unslotted: list[dict[str, Any]] = []
        for item in raw:
            require(isinstance(item, dict), "Each peer entry must be a JSON object")
            hotkey = item.get("hotkey")
            require(isinstance(hotkey, str) and bool(hotkey.strip()), "Peer missing 'hotkey'")
            url = _normalize_peer_url(item)
            slot = str(item["slot"]) if item.get("slot") is not None else None
            role = (
                normalize_role(item["role"])
                if item.get("role") is not None
                else (SLOT_TO_ROLE[slot] if slot in SLOT_TO_ROLE else None)
            )
            require(role in ("challenge", "audit"), "Peer entry must specify 'role' or valid 'slot'")
            if slot is not None:
                require(
                    slot in SLOT_TO_ROLE and SLOT_TO_ROLE[slot] == role,
                    f"Slot {slot!r} mismatches role {role!r}",
                )
                require(slot not in peers, f"Duplicate slot {slot!r} in peers.json")
                peers[slot] = dict(
                    slot=slot,
                    role=role,
                    hotkey=hotkey.strip(),
                    url=url,
                    name=str(item.get("name", f"miner-{slot}")),
                )
            else:
                unslotted.append(
                    dict(
                        role=role,
                        hotkey=hotkey.strip(),
                        url=url,
                        name=str(item.get("name", "miner")),
                    )
                )
        for slot, req_role in SLOT_TO_ROLE.items():
            if slot in peers:
                continue
            match = next((p for p in unslotted if p["role"] == req_role), None)
            require(match is not None, f"Missing peer for slot {slot} ({req_role})")
            unslotted.remove(match)
            peers[slot] = {**match, "slot": slot}
    else:
        raise ValueError("peers.json must be a JSON object or 4-element array")

    require(
        len({p["hotkey"] for p in peers.values()}) == 4,
        "Four distinct miner hotkeys are required",
    )
    return peers


def post_endpoint(
    endpoint_url: str, path: str, packet: dict[str, Any], timeout: float
) -> dict[str, Any]:
    """Send a signed canonical JSON POST request over real TCP HTTP(S)."""
    parts = urlsplit(endpoint_url)
    require(
        parts.scheme in ("http", "https") and bool(parts.hostname),
        f"Invalid peer endpoint URL {endpoint_url!r}",
    )
    port = parts.port or (443 if parts.scheme == "https" else 80)
    conn_cls = (
        http.client.HTTPSConnection
        if parts.scheme == "https"
        else http.client.HTTPConnection
    )
    conn = conn_cls(parts.hostname, port, timeout=timeout)
    try:
        conn.request(
            "POST",
            path,
            body=canonical(packet["body"]),
            headers={**packet["headers"], "Content-Type": "application/json"},
        )
        resp = conn.getresponse()
        require(resp.status == 200, f"Miner refused task ({resp.status})")
        data = resp.read(LIMIT_BYTES + 1)
        require(len(data) <= LIMIT_BYTES, "Report too large")
        body = json.loads(data)
        require(canonical(body) == data, "Unexpected response format")
        headers = {
            k: v
            for k, v in resp.getheaders()
            if k.lower().startswith("x-bittensor-")
        }
        return dict(headers=headers, body=body)
    finally:
        conn.close()


class RemoteValidator:
    """Validator RPC client talking to standalone miners over real TCP HTTP(S)."""

    def __init__(
        self,
        key: Any,
        peers: dict[str, dict[str, Any]],
        spec: dict[str, Any],
        *,
        timeout: float | None = None,
        metrics: NodeMetrics | None = None,
    ):
        self.key = key
        self.peers = peers
        self.spec = spec
        self.timeout = (
            float(timeout)
            if timeout is not None
            else float(spec["call_timeout"])
        )
        self.nonces = bt.http_auth.InMemoryNonceStore()
        self.log: list[dict[str, Any]] = []
        self.metrics = metrics

    def ask(self, op: str, uid: str, v: str, seal: Any) -> dict[str, Any]:
        miner = self.peers[uid]
        endpoint_url = _normalize_peer_url(miner)
        body = dict(contract=self.spec, uid=uid, version=v, seal=seal)
        req = envelope(self.key, miner["hotkey"], BASE + op, body)
        t0 = time.monotonic()
        try:
            response = post_endpoint(endpoint_url, BASE + op, req, self.timeout)
            elapsed = time.monotonic() - t0
            require(elapsed <= self.spec["call_timeout"], "Deadline exceeded")
            answer = receive(
                response,
                BASE + op + "/result",
                miner["hotkey"],
                self.key.ss58_address,
                self.nonces,
            )
            require(
                answer["request_hash"] == digest(req)
                and answer["scope"] == digest(self.spec)
                and answer["uid"] == uid
                and answer["version"] == v,
                "Invalid response binding",
            )
            if self.metrics:
                self.metrics.inc("bb_validator_exchanges_total", op=op, status="ok")
                self.metrics.observe_latency(
                    "bb_validator_peer_latency_seconds", elapsed, slot=uid
                )
            return dict(
                op=op,
                uid=uid,
                version=v,
                request=req,
                response=response,
                elapsed_ms=round(1000 * elapsed, 3),
            )
        except (
            OSError,
            http.client.HTTPException,
            ValueError,
            TypeError,
            KeyError,
            bt.http_auth.AuthError,
        ) as exc:
            elapsed = time.monotonic() - t0
            if self.metrics:
                self.metrics.inc("bb_validator_exchanges_total", op=op, status="fault")
                if isinstance(exc, bt.http_auth.AuthError):
                    self.metrics.inc(
                        "bb_auth_failures_total", reason=type(exc).__name__
                    )
                self.metrics.observe_latency(
                    "bb_validator_peer_latency_seconds", elapsed, slot=uid
                )
            return dict(
                op=op,
                uid=uid,
                version=v,
                request=req,
                response=None,
                fault=type(exc).__name__,
                elapsed_ms=round(1000 * elapsed, 3),
            )

    def parallel(
        self, op: str, uids: tuple[str, ...], v: str = "v1", seal: Any = None
    ) -> dict[str, Any]:
        with ThreadPoolExecutor(max_workers=2) as threads:
            pairs = list(threads.map(lambda uid: self.ask(op, uid, v, seal), uids))
        self.log.extend(pairs)
        return {
            p["uid"]: p["response"]["body"]["result"]
            for p in pairs
            if p["response"] is not None
        }


def run_remote_market(
    key: Any,
    peers: dict[str, dict[str, Any]],
    task: str,
    seed: int = 0,
    *,
    single_version: str | None = None,
    budget_points: int = 100,
    order_id: str | None = None,
    timeout: float | None = None,
    metrics: NodeMetrics | None = None,
) -> dict[str, Any]:
    """Execute one full signed competition round over standalone TCP miner endpoints."""
    require(set(peers) == set(SLOT_TO_ROLE), "Four peer slots ('1'..'4') are required")
    registry = {uid: peers[uid]["hotkey"] for uid in ("1", "2", "3", "4")}
    require(
        key.ss58_address not in registry.values(),
        "Validator hotkey cannot also be a miner hotkey",
    )
    versions = editions(single_version)
    first = versions[0]
    draws = {v: secrets.token_hex(32) for v in versions}
    spec = contract(
        task,
        secrets.token_hex(16) if order_id is None else order_id,
        registry,
        seed,
        {v: digest(n) for v, n in draws.items()},
        chain=None,
        single_version=single_version,
        budget_points=budget_points,
    )
    actor = RemoteValidator(key, peers, spec, timeout=timeout, metrics=metrics)
    commits = actor.parallel("commit", ("1", "2"), first)
    actor.parallel(
        "reveal",
        ("1", "2"),
        first,
        seal={
            uid: r.get("commitment")
            for uid, r in commits.items()
            if isinstance(r, dict)
        },
    )
    actor.parallel("audit", ("3", "4"), first)
    if len(versions) == 2:
        _, _, repair, _, _ = validate_round(
            spec, key.ss58_address, actor.log, draws, initial=True
        )
        actor.parallel("audit", ("3", "4"), "v2", seal=repair)
    result = settle(spec, key.ss58_address, actor.log, draws)
    note = sign_statement(
        key,
        dict(
            order=spec["order"],
            result=digest(result),
            certificate=certificate_id(result),
        ),
    )
    receipt = dict(
        contract=spec,
        validator=key.ss58_address,
        transcript=actor.log,
        draw_openings=draws,
        result=result,
        attestation=note,
        simulation=True,
    )
    verify_market(receipt)
    return receipt


def _load_key_or_wallet(
    *,
    wallet_name: str | None,
    wallet_hotkey: str | None,
    wallet_path: Path | None,
    ephemeral_key: bool,
    require_wallet: bool = False,
    allow_implicit_ephemeral: bool = False,
) -> tuple[Any, bt.Wallet | None]:
    has_any_wallet = bool(wallet_name or wallet_hotkey)
    if ephemeral_key:
        require(
            not has_any_wallet,
            "Cannot combine --ephemeral-key with --wallet-name/--wallet-hotkey",
        )
        require(
            not require_wallet,
            "--ephemeral-key cannot be used with on-chain Testnet operations "
            "(--announce / --set-weights); provide --wallet-name and --wallet-hotkey",
        )
        return fresh_key(), None
    if not has_any_wallet and allow_implicit_ephemeral and not require_wallet:
        return fresh_key(), None
    require(
        bool(wallet_name and wallet_hotkey),
        "Provide --wallet-name and --wallet-hotkey, or pass --ephemeral-key for offline runs",
    )
    w = build_wallet(wallet_name, wallet_hotkey, wallet_path)
    require(
        w.hotkey_file.exists_on_device(),
        f"Hotkey file not found for wallet={wallet_name!r}, hotkey={wallet_hotkey!r}",
    )
    return w.hotkey, w


def _install_signal_handlers(stop_event: threading.Event) -> None:
    def _handle(signum: int, _frame: Any) -> None:
        stop_event.set()

    signal.signal(signal.SIGTERM, _handle)
    signal.signal(signal.SIGINT, _handle)


def _write_json(path: Path, payload: dict[str, Any], *, overwrite: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if overwrite:
        tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)
    else:
        with path.open("x", encoding="utf-8") as f:
            f.write(text)


def _round_summary(
    bundle: dict[str, Any], testnet_doc: dict[str, Any] | None = None
) -> dict[str, Any]:
    doc = bundle["market"]
    res = doc["result"]
    out = dict(
        task=doc["contract"]["benchmark"]["task"],
        order=doc["contract"]["order"],
        validator=doc["validator"],
        verified_exchanges=sum(t["response"] is not None for t in doc["transcript"]),
        changes=[v["changes"] for v in res["versions"].values()],
        recomputed=[v["recomputed"] for v in res["versions"].values()],
        budget_points=doc["contract"]["budget"] / 100,
        simulated_points={u: val / 100 for u, val in res["paid"].items()},
        proposed_weights=res["proposed_weights"],
        refund=res["refund"] / 100,
        versions=doc["contract"]["version_order"],
        certificate=certificate_id(res),
        certificate_status="issued_at_snapshot" if res["certificate"] else "withheld",
        real_tokens=False,
    )
    if testnet_doc is not None:
        tp = testnet_doc["testnet"]
        out["testnet"] = dict(
            network=tp["network"],
            netuid=tp["netuid"],
            validator_uid=tp["validator_uid"],
            uid_by_actor=tp["uid_by_actor"],
            weights_mode=tp["weights_mode"],
            burned_to_uid0=tp["burned_to_uid0"],
            weights_u16=tp["weights_u16"],
            commitment_blake2b=tp["commitment_blake2b"],
            observed_block=tp["observed_block"],
            transactions=tp["transactions"],
        )
    return out


def _run_miner(args: argparse.Namespace) -> None:
    if args.announce:
        require(
            args.netuid is not None and bool(args.external_ip),
            "--announce requires --netuid and --external-ip",
        )
        resolve_testnet_endpoint(args.network)

    key, wallet = _load_key_or_wallet(
        wallet_name=args.wallet_name,
        wallet_hotkey=args.wallet_hotkey,
        wallet_path=args.wallet_path,
        ephemeral_key=args.ephemeral_key,
        require_wallet=bool(args.announce),
    )
    participant = NodeParticipant(
        key=key,
        role=args.role,
        task=args.task,
        name=args.name,
        slot=args.slot,
        strategy=args.strategy,
        allowed_validator=args.validator_hotkey,
    )
    httpd = build_miner_server(args.host, args.port, participant)
    bound_host, bound_port = httpd.server_address[:2]

    announcement = None
    if args.announce:
        async def _announce() -> dict[str, Any]:
            async with open_testnet_client(args.network) as (client, _, _, _):
                return await announce_miner_endpoint(
                    client,
                    wallet,
                    netuid=args.netuid,
                    role=args.role,
                    slot=args.slot,
                    task=args.task,
                    external_ip=args.external_ip,
                    port=bound_port,
                    name=args.name,
                    scheme=args.scheme,
                    serve_axon=not args.no_serve_axon,
                )

        try:
            announcement = asyncio.run(_announce())
        except BaseException:
            httpd.server_close()
            raise

    stop_event = threading.Event()
    _install_signal_handlers(stop_event)

    server_thread = threading.Thread(
        target=httpd.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True
    )
    server_thread.start()

    connect_host = (
        "127.0.0.1"
        if bound_host in ("0.0.0.0", "")
        else ("::1" if bound_host == "::" else bound_host)
    )
    formatted_host = f"[{connect_host}]" if ":" in connect_host else connect_host
    startup = dict(
        status="listening",
        service="benchmark-bounty-miner",
        name=participant.name,
        role=participant.role_label,
        contract_role=participant.contract_role,
        slot=participant.slot,
        task=participant.task,
        hotkey=participant.hotkey,
        host=bound_host,
        port=bound_port,
        url=f"{args.scheme}://{formatted_host}:{bound_port}",
        pid=os.getpid(),
        announced=announcement,
    )
    if args.ready_file:
        _write_json(args.ready_file, startup, overwrite=True)
    print(json.dumps(startup, ensure_ascii=False), flush=True)

    try:
        while not stop_event.is_set():
            stop_event.wait(0.25)
    finally:
        httpd.shutdown()
        httpd.server_close()
        server_thread.join(timeout=3.0)


def _run_validator(args: argparse.Namespace) -> None:
    require(
        valid_budget(args.budget),
        "Budget must be 10 to 10000 points in steps of 10",
    )
    require(0 <= args.seed <= 999, "seed must be in 0..999")
    if args.set_weights:
        require(
            args.netuid is not None,
            "--set-weights requires --netuid (and --network test)",
        )
    if args.netuid is not None or args.set_weights:
        resolve_testnet_endpoint(args.network)
    require(
        math.isfinite(args.timeout) and args.timeout > 0,
        "--timeout must be a finite positive number",
    )
    if args.loop:
        require(
            math.isfinite(args.interval) and args.interval > 0,
            "--interval must be a finite positive number when --loop is enabled",
        )
        if args.max_rounds is not None:
            require(args.max_rounds >= 1, "--max-rounds must be >= 1")

    key, wallet = _load_key_or_wallet(
        wallet_name=args.wallet_name,
        wallet_hotkey=args.wallet_hotkey,
        wallet_path=args.wallet_path,
        ephemeral_key=args.ephemeral_key,
        require_wallet=bool(args.set_weights),
        allow_implicit_ephemeral=True,
    )

    metrics = NodeMetrics(
        service="validator",
        base_labels={"task": args.task, "hotkey": key.ss58_address[:12]},
    )

    metrics_httpd = None
    metrics_thread = None
    if args.metrics_port is not None:
        metrics_httpd = build_validator_metrics_server(
            args.metrics_host,
            args.metrics_port,
            hotkey=key.ss58_address,
            task=args.task,
            metrics=metrics,
        )
        metrics_thread = threading.Thread(
            target=metrics_httpd.serve_forever,
            kwargs={"poll_interval": 0.2},
            daemon=True,
        )
        metrics_thread.start()

    stop_event = threading.Event()
    _install_signal_handlers(stop_event)

    async def _discover_peers() -> dict[str, dict[str, Any]]:
        async with open_testnet_client(args.network) as (client, _, _, _):
            disc = await discover_testnet_peers(
                client,
                args.netuid,
                task=args.task,
                exclude_hotkeys={key.ss58_address},
            )
            require(
                disc["complete"],
                f"Incomplete Testnet peer set on netuid {args.netuid}: "
                f"found slots {sorted(disc['peers'])}, need ['1', '2', '3', '4']",
            )
            return disc["peers"]

    async def _publish(bundle: dict[str, Any]) -> dict[str, Any]:
        async with open_testnet_client(args.network) as (client, _, _, _):
            return await publish_testnet_result(
                client,
                wallet,
                bundle,
                netuid=args.netuid,
                network=args.network,
                burn_uid0_on_zero=args.burn_uid0_on_zero,
            )

    async def _publish_burn(reason: str) -> dict[str, Any]:
        async with open_testnet_client(args.network) as (client, _, _, _):
            return await publish_uid0_burn(
                client,
                wallet,
                netuid=args.netuid,
                reason=reason,
                network=args.network,
            )

    def _resolve_out_paths(round_idx: int) -> tuple[Path | None, Path | None, bool]:
        if args.out is None:
            return None, args.testnet_out, bool(args.overwrite)
        if args.loop and (args.out.is_dir() or str(args.out).endswith(os.sep)):
            args.out.mkdir(parents=True, exist_ok=True)
            receipt_path = args.out / f"round-{round_idx:04d}.json"
            testnet_path = (
                args.testnet_out
                if args.testnet_out is not None
                else (args.out / f"round-{round_idx:04d}.testnet.json")
            )
            return receipt_path, testnet_path, True
        testnet_path = args.testnet_out
        if testnet_path is None and args.set_weights:
            testnet_path = args.out.with_suffix(".testnet.json")
        return args.out, testnet_path, bool(args.overwrite or args.loop)

    def _execute_one(round_idx: int) -> dict[str, Any]:
        t0 = time.monotonic()
        peers = (
            load_peers_file(args.peers)
            if args.peers is not None
            else asyncio.run(_discover_peers())
        )
        round_seed = (args.seed + round_idx - 1) % 1000 if args.loop else args.seed
        receipt = run_remote_market(
            key,
            peers,
            args.task,
            seed=round_seed,
            single_version=args.single_version,
            budget_points=args.budget,
            timeout=args.timeout,
            metrics=metrics,
        )
        bundle = dict(format=FORMAT, market=receipt, chain=None)
        verify_bundle(bundle)

        testnet_doc = None
        if args.set_weights:
            try:
                testnet_doc = asyncio.run(_publish(bundle))
                mode = testnet_doc["testnet"]["weights_mode"]
                metrics.inc("bb_validator_weight_sets_total", mode=mode, status="ok")
                metrics.set_gauge("bb_validator_last_weight_set_ok", 1.0)
            except Exception:
                metrics.inc("bb_validator_weight_sets_total", mode="unknown", status="error")
                metrics.set_gauge("bb_validator_last_weight_set_ok", 0.0)
                raise

        receipt_path, testnet_path, overwrite = _resolve_out_paths(round_idx)
        if receipt_path is not None:
            _write_json(receipt_path, bundle, overwrite=overwrite)
        if testnet_doc is not None and testnet_path is not None:
            _write_json(testnet_path, testnet_doc, overwrite=overwrite)

        duration = time.monotonic() - t0
        metrics.inc("bb_validator_rounds_total", task=args.task, status="ok")
        metrics.set_gauge("bb_validator_last_round_duration_seconds", duration)
        summary = _round_summary(bundle, testnet_doc)
        summary["round"] = round_idx
        summary["duration_seconds"] = round(duration, 3)
        return summary

    try:
        if not args.loop:
            try:
                summary = _execute_one(1)
            except FrozenRound as exc:
                metrics.inc("bb_validator_rounds_total", task=args.task, status="frozen")
                if args.set_weights and args.burn_uid0_on_zero:
                    burn_info = asyncio.run(_publish_burn(str(exc)))
                    metrics.inc(
                        "bb_validator_weight_sets_total",
                        mode=burn_info["weights_mode"],
                        status="burn_uid0",
                    )
                    metrics.set_gauge("bb_validator_last_weight_set_ok", 1.0)
                    print(
                        json.dumps(
                            dict(status="frozen_burned_uid0", error=str(exc), burn=burn_info),
                            indent=2,
                            ensure_ascii=False,
                        ),
                        flush=True,
                    )
                    return
                raise
            print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)
            return

        round_idx = 0
        while not stop_event.is_set():
            round_idx += 1
            try:
                summary = _execute_one(round_idx)
                print(json.dumps(summary, ensure_ascii=False), flush=True)
            except FrozenRound as exc:
                metrics.inc("bb_validator_rounds_total", task=args.task, status="frozen")
                burn_info = None
                if args.set_weights and args.burn_uid0_on_zero:
                    try:
                        burn_info = asyncio.run(_publish_burn(str(exc)))
                        metrics.inc(
                            "bb_validator_weight_sets_total",
                            mode=burn_info["weights_mode"],
                            status="burn_uid0",
                        )
                        metrics.set_gauge("bb_validator_last_weight_set_ok", 1.0)
                    except Exception as burn_exc:
                        metrics.inc(
                            "bb_validator_weight_sets_total",
                            mode="burn_uid0",
                            status="error",
                        )
                        metrics.set_gauge("bb_validator_last_weight_set_ok", 0.0)
                        burn_info = dict(error=str(burn_exc))
                print(
                    json.dumps(
                        dict(
                            round=round_idx,
                            status="frozen",
                            error=str(exc),
                            burn=burn_info,
                        ),
                        ensure_ascii=False,
                    ),
                    file=sys.stderr,
                    flush=True,
                )
            except Exception as exc:
                metrics.inc("bb_validator_rounds_total", task=args.task, status="error")
                print(
                    json.dumps(
                        dict(round=round_idx, status="error", error=str(exc)),
                        ensure_ascii=False,
                    ),
                    file=sys.stderr,
                    flush=True,
                )
            if args.max_rounds is not None and round_idx >= args.max_rounds:
                break
            stop_event.wait(args.interval)
    finally:
        if metrics_httpd is not None:
            metrics_httpd.shutdown()
            metrics_httpd.server_close()
        if metrics_thread is not None:
            metrics_thread.join(timeout=3.0)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m subnet.node",
        description="Standalone multi-host BenchmarkBounty miner and validator daemons.",
    )
    sub = parser.add_subparsers(dest="mode", required=True)

    p_miner = sub.add_parser("miner", help="Run a standalone TCP miner HTTP daemon")
    p_miner.add_argument(
        "--role",
        choices=("challenger", "auditor", "challenge", "audit"),
        required=True,
    )
    p_miner.add_argument("--name", required=True, help="Human-readable miner identifier")
    p_miner.add_argument("--task", choices=TASKS, required=True)
    p_miner.add_argument("--host", default="0.0.0.0")
    p_miner.add_argument("--port", type=int, required=True)
    p_miner.add_argument("--slot", choices=("1", "2", "3", "4"), default=None)
    p_miner.add_argument("--strategy", default=None)
    p_miner.add_argument("--validator-hotkey", default=None)
    p_miner.add_argument("--wallet-name", default=None)
    p_miner.add_argument("--wallet-hotkey", default=None)
    p_miner.add_argument("--wallet-path", type=Path, default=None)
    p_miner.add_argument("--ephemeral-key", action="store_true")
    p_miner.add_argument("--network", default=TESTNET_NETWORK)
    p_miner.add_argument("--netuid", type=int, default=None)
    p_miner.add_argument("--external-ip", default=None)
    p_miner.add_argument("--scheme", choices=("http", "https"), default="http")
    p_miner.add_argument("--announce", action="store_true")
    p_miner.add_argument("--no-serve-axon", action="store_true")
    p_miner.add_argument("--ready-file", type=Path, default=None)

    p_val = sub.add_parser("validator", help="Run a standalone TCP validator")
    p_val.add_argument("--task", choices=TASKS, default=MATH)
    p_val.add_argument("--peers", type=Path, default=None)
    p_val.add_argument("--network", default=TESTNET_NETWORK)
    p_val.add_argument("--netuid", type=int, default=None)
    p_val.add_argument("--wallet-name", default=None)
    p_val.add_argument("--wallet-hotkey", default=None)
    p_val.add_argument("--wallet-path", type=Path, default=None)
    p_val.add_argument("--ephemeral-key", action="store_true")
    p_val.add_argument("--seed", type=int, default=0)
    p_val.add_argument("--budget", type=int, default=100)
    p_val.add_argument("--single-version", choices=("v1", "v2"), default=None)
    p_val.add_argument("--set-weights", action="store_true")
    p_val.add_argument("--burn-uid0-on-zero", action="store_true")
    p_val.add_argument("--out", type=Path, default=None)
    p_val.add_argument("--testnet-out", type=Path, default=None)
    p_val.add_argument("--overwrite", action="store_true")
    p_val.add_argument("--loop", action="store_true")
    p_val.add_argument("--interval", type=float, default=300.0)
    p_val.add_argument("--max-rounds", type=int, default=None)
    p_val.add_argument("--metrics-host", default="127.0.0.1")
    p_val.add_argument("--metrics-port", type=int, default=None)
    p_val.add_argument("--timeout", type=float, default=DEFAULT_HTTP_TIMEOUT)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.mode == "validator":
        has_peers = args.peers is not None
        has_chain_discovery = args.netuid is not None and not has_peers
        if not has_peers and not has_chain_discovery:
            parser.error("Provide --peers <peers.json> OR (--network test --netuid <N>)")
        _run_validator(args)
    else:
        _run_miner(args)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RuntimeError,
        bt.http_auth.AuthError,
    ) as exc:
        print(f"Node error: {exc}", file=sys.stderr)
        raise SystemExit(1)
