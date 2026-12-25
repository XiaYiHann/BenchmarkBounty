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


def test_bilingual_ssr_and_assets_integrity(desk_server):
    status, ctype, data_zh = _req(desk_server, "GET", "/")
    assert status == 200 and "text/html" in ctype
    html_zh = data_zh.decode("utf-8")
    assert '<html lang="zh-CN">' in html_zh
    assert 'data-lang="zh"' in html_zh
    assert "BENCHMARK BOUNTY" in html_zh
    assert 'id="lang-toggle"' in html_zh
    assert 'data-tab="protocol"' in html_zh
    assert "评测广场" in html_zh

    status, ctype, data_en = _req(desk_server, "GET", "/?lang=en")
    assert status == 200 and "text/html" in ctype
    html_en = data_en.decode("utf-8")
    assert '<html lang="en">' in html_en
    assert 'data-lang="en"' in html_en
    assert "BENCHMARK BOUNTY" in html_en
    assert "Marketplace" in html_en
    assert "Protocol" in html_en
    assert "Verify &amp; Proofs" in html_en
    assert 'class="lang-btn active" data-lang-btn="en"' in html_en

    status, ctype, data_zh_param = _req(desk_server, "GET", "/?lang=zh")
    assert status == 200 and 'data-lang="zh"' in data_zh_param.decode("utf-8")

    status, ctype, js_bytes = _req(desk_server, "GET", "/assets/app.js")
    assert status == 200 and "javascript" in ctype
    js_text = js_bytes.decode("utf-8")
    assert "bb_lang" in js_text
    assert "/api/protocol" in js_text
    assert "收入已资助" in js_text
    assert "make demo" in js_text or "repro_commands" in js_text


def test_protocol_endpoint_and_honest_badges(desk_server):
    status, ctype, data = _req(desk_server, "GET", "/api/protocol")
    assert status == 200 and "application/json" in ctype
    proto = json.loads(data)

    assert proto["schema"] == "benchmark-bounty/protocol-summary/v1"
    assert proto["context"] == "archived_devnet_simulated_points"
    assert proto["real_tokens"] is False
    assert proto["mainnet_deployed"] is False
    assert proto["distinct_operators_proven"] is False
    assert proto["field_utility"] is None

    assert len(proto["stages"]) == 6
    assert [s["title_en"] for s in proto["stages"]] == [
        "Publish",
        "Commit-Reveal Challenge",
        "Dual Audit v1",
        "Repair & Audit v2",
        "Settle",
        "On-Chain Commitment & Yuma",
    ]

    py = proto["pooled_yuma"]
    assert py["netuid"] == 8
    assert py["real_tokens"] is False
    assert round(py["weights"]["1"] * 100, 2) == 34.48
    assert round(py["weights"]["2"] * 100, 2) == 34.48
    assert round(py["weights"]["3"] * 100, 2) == 15.52
    assert round(py["weights"]["4"] * 100, 2) == 15.52

    inf = proto["infra_flip"]
    assert inf["differences"] == 65
    assert inf["total_rows"] == 128
    assert inf["reversed_releases"] == 8
    assert inf["round_robin_completed"] == 0
    assert inf["serial_completed"] == 31

    mf = proto["math_fix"]
    assert mf["in_scope"] == 5709
    assert mf["v1_changes"] == 84
    assert mf["v2_changes"] == 0

    ut = proto["utility_delivery"]
    assert ut["load8_completed_delta"] == 16
    assert ut["load2_delta"] == 0
    assert ut["lab_only"] is True
    assert ut["affects_payout"] is False

    bq = proto["buyer_quorum"]
    assert bq["distinct_buyer_keys"] == 5
    assert bq["min_buyers"] == 5
    assert bq["distinct_operators_proven"] is False

    assert [c["cmd"] for c in proto["repro_commands"]] == [
        "make demo",
        "make replay",
        "make check",
    ]

    # Bootstrap includes matching protocol summary and English VSR prompt
    status, _, boot_raw = _req(desk_server, "GET", "/api/bootstrap")
    assert status == 200
    boot = json.loads(boot_raw)
    assert boot["protocol_summary"]["pooled_yuma"]["netuid"] == 8
    assert boot["vsr_summary"]["problem_table"][0].get("prompt_en")

    status, _, row_raw = _req(desk_server, "GET", "/api/vsr/row?id=M266.00")
    assert status == 200
    row = json.loads(row_raw)
    assert "divisible by 3" in row["prompt_en"]

    # Provenance cards & embeddable SVG badges
    assert len(proto["provenance"]) == 3
    for item in proto["provenance"]:
        assert item["commitment_blake2b"]
        assert item["receipt_sha256"]
        assert item["issuer"].startswith("5")
        assert item["real_tokens"] is False
        code, ctype, svg = _req(desk_server, "GET", item["badge_url"])
        assert code == 200 and "image/svg+xml" in ctype
        assert b"<svg" in svg and b"Devnet" in svg

    code, _, _ = _req(desk_server, "GET", "/badge/nonexistent.svg")
    assert code == 404
