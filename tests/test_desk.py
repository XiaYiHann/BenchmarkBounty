"""End-to-end HTTP API tests for the Targon-inspired Benchmark Bounty web desk."""

import http.client
import json
import threading
from http.server import ThreadingHTTPServer

import pytest

from bounty import desk
from bounty.ledger.service import Store


@pytest.fixture()
def desk_server(tmp_path):
    db = Store(tmp_path / "desk.db")
    server = ThreadingHTTPServer(("127.0.0.1", 0), desk.make_handler(db))
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield port
    finally:
        server.shutdown()
        server.server_close()


def _req(port, method, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
    headers = {}
    raw = None
    if body is not None:
        raw = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    try:
        conn.request(method, path, body=raw, headers=headers)
        resp = conn.getresponse()
        data = resp.read()
        return resp.status, resp.getheader("Content-Type", ""), data
    finally:
        conn.close()


def test_static_health_and_bootstrap(desk_server):
    status, ctype, data = _req(desk_server, "GET", "/_stcore/health")
    assert status == 200 and data == b"ok"

    status, ctype, data = _req(desk_server, "GET", "/")
    assert status == 200 and "text/html" in ctype and b"BENCHMARK BOUNTY" in data

    status, _, data = _req(desk_server, "GET", "/assets/app.css")
    assert status == 200 and b"--bg: #0B0F17" in data

    status, _, data = _req(desk_server, "GET", "/api/infra/rows")
    assert status == 200
    infra_payload = json.loads(data)
    assert len(infra_payload["rows"]) == 128

    status, _, data = _req(desk_server, "GET", "/api/bootstrap")
    assert status == 200
    boot = json.loads(data)
    assert boot["vsr_summary"]["in_scope"] == 5709
    assert boot["vsr_summary"]["false_negative"] == 84
    assert len(boot["m266_samples"]) == 16
    assert len(boot["cases"]) == 5
    assert boot["subnet_summary"]["cases"]["infra"]["chain"]["netuid"] == 4
    assert len(boot["discovery_matrix"]) == 6


def test_order_replay_and_export(desk_server):
    status, _, data = _req(desk_server, "POST", "/api/orders/replay", {})
    assert status == 200
    order = json.loads(data)
    assert order["closed"] is True
    assert order["balance"] == 0
    assert order["versions"]["v2"]["certificate"] is not None
    assert order["proposed_weights"] == {"1": 0.7, "3": 0.15, "4": 0.15}

    status, _, raw = _req(desk_server, "GET", f"/api/orders/{order['id']}/export")
    assert status == 200
    exported = json.loads(raw)
    assert exported["id"] == order["id"] and exported["balance"] == 0


def test_arena_preview_and_run(desk_server):
    status, _, data = _req(
        desk_server, "GET", "/api/arena/preview?left=random&right=round_robin&seed=0"
    )
    assert status == 200
    preview = json.loads(data)
    assert preview["first_mover"] == "Nova" and len(preview["turns"]) == 6

    status, _, data = _req(
        desk_server,
        "POST",
        "/api/arena/run",
        {"left": "random", "right": "round_robin", "seed": 0},
    )
    assert status == 200
    order = json.loads(data)
    assert order["closed"] is True
    assert order["proposed_weights"]["2"] == 0.7


def test_live_multiprocess_subnet_dual_root(desk_server):
    status, _, data = _req(
        desk_server,
        "POST",
        "/api/subnet/run",
        {"task": "retrieval-at-2", "seed": 0},
    )
    assert status == 200
    res = json.loads(data)
    assert res["verified"] is True
    assert len(res["peers"]) == 4
    assert len({p["pid"] for p in res["peers"].values()}) == 4
    assert len(res["transcript"]) == 8
    assert res["paid"]["1"] == 3500 and res["paid"]["2"] == 3500
    assert res["paid"]["3"] == 1500 and res["paid"]["4"] == 1500


def test_certificate_funded_review(desk_server, monkeypatch):
    from bounty.audit import miner, verify_receipt
    from bounty.protocol import digest

    _, _, raw = _req(desk_server, "POST", "/api/orders/replay", {})
    order = json.loads(raw)
    path = "/api/orders/" + order["id"]

    def act(action, status=200, **extra):
        code, _, raw = _req(
            desk_server,
            "POST",
            path + "/action",
            dict({"revision": order["revision"], "action": action}, **extra),
        )
        assert code == status, raw[:120]
        if code == 200:
            order.update(json.loads(raw))

    act("purchase", 400, buyer="Publisher")
    act("purchase", buyer="Buyer-1")
    act("purchase", 400, buyer="Buyer-1")
    act("purchase", 400, buyer="Buyer-2", revision=0)
    for i in range(2, 6):
        act("reaudit", 400)
        act("purchase", buyer=f"Buyer-{i}")
    assert order["market"]["reserve"] == 1000
    with monkeypatch.context() as mp:
        mp.setattr(miner, "audit_labels", lambda *_: {})
        act("reaudit", 400)
    act("reaudit")
    act("reaudit", 400)
    raw = json.loads(_req(desk_server, "GET", path + "/export")[2])
    assert verify_receipt.check(raw)["market"] == order["market"]
    assert raw["events"][-1]["payments"] == {"5": 75, "6": 75}
    raw["events"][-1]["returned"] += 1
    raw["snapshot_sha256"] = digest(
        {
            k: v
            for k, v in raw.items()
            if k
            not in (
                "actors",
                "snapshot_sha256",
                "simulated",
                "units",
                "balance",
                "proposed_weights",
            )
        }
    )
    with pytest.raises(ValueError, match="commerce receipt"):
        verify_receipt.check(raw)
    act("revoke", reason="withdraw")
    act("purchase", 400, buyer="Buyer-1")
    assert order["market"]["reserve"] == 850
