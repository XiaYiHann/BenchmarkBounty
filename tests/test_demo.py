"""Acceptance checks for the live hackathon command and its offline fallback."""

import json
import subprocess
import sys
from copy import deepcopy

import pytest

from bounty.protocol import ROOT, canonical, digest
from subnet import api, demo
from subnet.audit import load
from subnet.proof import verify_bundle


def test_replay_projection_and_api_payloads_agree():
    bundle = load(ROOT / "evidence/economy", "window.json")
    run = demo.prepare(bundle)
    assert canonical(run) == canonical(load(ROOT / "evidence/demo", "replay.json"))
    assert run["mode"] == "archived" and run["real_tokens"] is False
    assert run["phases"] == [
        "Publish",
        "Challenge",
        "Verify",
        "Improve",
        "Certify",
        "Use & Trade",
    ]
    assert run["math"]["changes"] == [84, 0] and run["math"]["rows"] == 5709
    assert run["infra"]["changes"] == [65, 0] and run["infra"]["rows"] == 128
    assert run["infra"]["paid"] == {"bounty": 70, "audit": 30}
    assert run["historical_localnet"]["yuma_block"] == 9457
    assert max(map(len, demo.lines(run))) <= 80
    text = "\n".join(demo.lines(run))
    assert "11 billed" in text and "1 retry free" in text
    assert text.index("PASS") < text.index("ARCHIVE ONLY") < text.index("NetUID")
    routes = api.endpoints(api.snapshot())
    for route, file in [
        ("/v1/community", "community/at-issuance.json"),
        ("/v1/community?withdrawal=1", "community/after-notice.json"),
        ("/v1/utility", "utility/report.json"),
    ]:
        assert routes[route] == canonical(load(ROOT / "evidence", file))
    changed = deepcopy(bundle)
    changed["market"]["result"]["usage"]["creator_income"] += 1
    with pytest.raises(ValueError):
        demo.prepare(changed)


def test_live_command_creates_a_new_replayable_receipt_and_avoids_overwrite(tmp_path):
    path = tmp_path / "round.json"
    cmd = [sys.executable, "-m", "subnet.demo", "--out", str(path), "--json"]
    proc = subprocess.run(
        cmd, cwd=ROOT, capture_output=True, text=True, timeout=90, check=True
    )
    view = json.loads(proc.stdout)
    saved = path.read_bytes()
    bundle = json.loads(saved)
    assert view["mode"] == "live_loopback" and bundle["chain"] is None
    assert view["receipt_digest"] == digest(bundle["market"])
    assert (
        view["infra"]["certificate"]
        != load(ROOT / "evidence/demo", "replay.json")["infra"]["certificate"]
    )
    assert verify_bundle(bundle)["usage"]["revenue"] == 11000
    assert view["market"]["reserve"] == 20.5
    assert view["worker_keys"] == 4 and view["validators"] == 1
    second = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=15)
    assert second.returncode != 0 and path.read_bytes() == saved
