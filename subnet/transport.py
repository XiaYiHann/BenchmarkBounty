"""Loopback-only, signed RPCs between one validator and separate miner processes."""

import http.client
import json
import multiprocessing as mp
import os
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer

import bittensor as bt

from bounty.protocol import canonical, digest
from subnet.tasks import audit, check_contract, investigate, require

BASE = "/benchmark-bounty/v1/"
LIMIT_BYTES = 128 * 1024


def fresh_key():
    return bt.sp_core.Keypair.create_from_seed(os.urandom(32))


def envelope(key, to, path, body):
    return {
        "headers": bt.http_auth.sign(
            key, method="POST", path=path, body=canonical(body), receiver_ss58=to
        ),
        "body": body,
    }


def receive(packet, path, sender, receiver, store, *, archived=False):
    h = packet["headers"]
    require(h["X-Bittensor-Hotkey"] == sender, "Unexpected sender")
    opts = {}
    if archived:
        # A saved transcript is validated at its signed time. Freshness was
        # checked against wall clock by both endpoints when it was created.
        opts["now_ns"] = int(h["X-Bittensor-Nonce"])
    viewer = bt.http_auth.verify(
        h,
        canonical(packet["body"]),
        method="POST",
        path=path,
        self_hotkey_ss58=receiver,
        expected_crypto_type=bt.CRYPTO_SR25519,
        nonce_store=store,
        **opts,
    )
    require(viewer.hotkey_ss58 == sender, "Mismatched signer")
    return packet["body"]


def commitment(scope, uid, reveal):
    return digest({"scope": scope, "uid": uid, "reveal": reveal})


class Participant:
    def __init__(self, uid, validator, strategies=None):
        self.uid = str(uid)
        self.validator = validator
        self.key = fresh_key()
        self.nonces = bt.http_auth.InMemoryNonceStore()
        self.pending = {}
        self.reviewed = {}
        self.strategies = strategies or {}

    def reply(self, op, packet):
        key = self.key.ss58_address
        body = receive(packet, BASE + op, self.validator, key, self.nonces)
        spec = body["contract"]
        task = check_contract(spec)
        scope = digest(spec)
        uid = self.uid
        require(
            body["uid"] == uid and spec["registry"][uid] == key,
            "Identity does not match order",
        )
        # Strategy is a private per-process setting. The assignment only
        # specifies the evaluation policy, report budget and audit methods.
        method = spec["policies"].get(uid)
        v = body["version"]
        if op in ("commit", "reveal"):
            require(
                v == spec["version_order"][0] and spec["roles"][uid] == "challenge",
                "Invalid role or edition",
            )
            if op == "commit":
                require(scope not in self.pending, "Already committed")
                from subnet.tasks import STRATEGIES

                default = STRATEGIES[task][int(uid) - 1]
                strategy = self.strategies.get(task, default)
                reports = investigate(task, strategy, spec["seed"], v)
                reveal = dict(salt=secrets.token_hex(32), reports=reports)
                self.pending[scope] = reveal
                result = {"commitment": commitment(scope, uid, reveal)}
            else:
                require(scope in self.pending, "No earlier commitment")
                result = self.pending.pop(scope)
                require(
                    body["seal"][uid] == commitment(scope, uid, result),
                    "Commitment not in the sealed round",
                )
        elif op == "audit":
            require(
                spec["roles"][uid] == "audit" and v in spec["version_order"],
                "Review role required",
            )
            if v == spec["version_order"][0]:
                require(
                    body["seal"] is None and scope not in self.reviewed,
                    "Review already issued",
                )
            else:
                repair = body["seal"]
                require(
                    scope in self.reviewed
                    and repair["prior"][uid] == self.reviewed[scope]
                    and repair["target"] == spec["benchmark"]["graders"][v]
                    and repair["scope"] == scope,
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
                else:
                    del self.reviewed[scope]
        else:
            raise ValueError("Unknown operation")
        response = dict(
            request_hash=digest(packet), scope=scope, uid=uid, version=v, result=result
        )
        return envelope(self.key, self.validator, BASE + op + "/result", response)


def serve(pipe, uid, validator, strategies):
    actor = Participant(uid, validator, strategies)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            try:
                n = int(self.headers.get("Content-Length", "0"))
                require(
                    0 < n <= LIMIT_BYTES
                    and self.path in (BASE + "commit", BASE + "reveal", BASE + "audit"),
                    "Bad message",
                )
                raw = self.rfile.read(n)
                body = json.loads(raw)
                require(canonical(body) == raw, "Noncanonical request body")
                headers = {
                    k: v
                    for k, v in self.headers.items()
                    if k.lower().startswith("x-bittensor-")
                }
                response = actor.reply(
                    self.path[len(BASE) :], dict(headers=headers, body=body)
                )
                data = canonical(response["body"])
                self.send_response(200)
                for k, v in response["headers"].items():
                    self.send_header(k, v)
            except (ValueError, KeyError, TypeError, bt.http_auth.AuthError):
                self.send_error(400, "Rejected signed task")
                return
            except Exception:
                self.send_error(503, "Miner did not complete the task")
                return
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    with HTTPServer(("127.0.0.1", 0), Handler) as httpd:
        httpd.timeout = 0.2
        pipe.send(
            dict(hotkey=actor.key.ss58_address, port=httpd.server_port, pid=os.getpid())
        )
        while not pipe.poll():
            httpd.handle_request()


@contextmanager
def pool(validator, strategies=None):
    ctx = mp.get_context("spawn")
    handles = {}
    try:
        for uid in ("1", "2", "3", "4"):
            parent, child = ctx.Pipe()
            proc = ctx.Process(
                target=serve,
                args=(child, uid, validator, (strategies or {}).get(uid)),
                name=f"bounty-miner-{uid}",
                daemon=True,
            )
            proc.start()
            child.close()
            handles[uid] = (proc, parent)
        peers = {}
        for uid, (proc, pipe) in handles.items():
            if not pipe.poll(30):
                raise TimeoutError("Miner failed to start")
            info = pipe.recv()
            require(
                proc.pid == info["pid"] and proc.is_alive(), "Invalid worker startup"
            )
            peers[uid] = info
        yield peers
    finally:
        for proc, pipe in handles.values():
            if proc.is_alive():
                try:
                    pipe.send("stop")
                except (BrokenPipeError, EOFError, OSError):
                    pass
            pipe.close()
        for proc, _ in handles.values():
            proc.join(timeout=1)
            if proc.is_alive():
                proc.terminate()
                proc.join(timeout=3)


def post(port, path, packet, timeout):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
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
            k: v for k, v in resp.getheaders() if k.lower().startswith("x-bittensor-")
        }
        return dict(headers=headers, body=body)
    finally:
        conn.close()


class Validator:
    def __init__(self, key, peers, spec):
        self.key = key
        self.peers = peers
        self.spec = spec
        self.nonces = bt.http_auth.InMemoryNonceStore()
        self.log = []

    def ask(self, op, uid, v, seal):
        miner = self.peers[uid]
        body = dict(contract=self.spec, uid=uid, version=v, seal=seal)
        req = envelope(self.key, miner["hotkey"], BASE + op, body)
        t0 = time.monotonic()
        try:
            response = post(miner["port"], BASE + op, req, self.spec["call_timeout"])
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
            # No response means no reward. A missing reviewer freezes certification.
            return dict(
                op=op,
                uid=uid,
                version=v,
                request=req,
                response=None,
                fault=type(exc).__name__,
                elapsed_ms=round(1000 * (time.monotonic() - t0), 3),
            )

    def parallel(self, op, uids, v="v1", seal=None):
        with ThreadPoolExecutor(max_workers=2) as threads:
            pairs = list(threads.map(lambda uid: self.ask(op, uid, v, seal), uids))
        self.log.extend(pairs)
        return {
            p["uid"]: p["response"]["body"]["result"]
            for p in pairs
            if p["response"] is not None
        }
