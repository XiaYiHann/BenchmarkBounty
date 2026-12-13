"""From the repo root run python3 scripts/web_story.py with Playwright and Chrome installed."""

import socket
import sqlite3
import subprocess
import tempfile
import time
import urllib.request
from contextlib import closing
from pathlib import Path

from playwright.sync_api import sync_playwright

out = Path(".scratch")
out.mkdir(exist_ok=True)
out = Path(tempfile.mkdtemp(prefix="web-story-", dir=out))
print(out, flush=True)
with tempfile.TemporaryDirectory() as d, socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    base = "http://127.0.0.1:" + str(port)
    proc = subprocess.Popen(
        ["./start.sh", "--port", str(port), "--db", d + "/story.db"]
    )
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(base, timeout=1).close()
                break
            except OSError:
                time.sleep(0.15)
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", headless=True)
            page = b.new_page()
            page.set_default_timeout(75000)
            page.goto(base)
            page.click("[data-tab=bounties]")
            page.click("#btn-toggle-publish")
            oid = None

            def act(id):
                with page.expect_response(
                    lambda r: r.request.method == "POST" and "/api/orders" in r.url
                ) as e:
                    page.click("#" + id)
                res = e.value
                assert res.ok, res.text()[:140]
                o = res.json()
                print(id, o["version"], o["balance"], flush=True)
                assert oid is None or oid == o["id"]
                return o

            o = act("pub-submit")
            oid = o["id"]
            act("btn-challenge")
            for v in ["v1", "v2"]:
                act("btn-verify")
                for uid in ["3", "4"]:
                    page.locator("#btn-audit:enabled").wait_for()
                    page.select_option("#auditor-select", uid)
                    act("btn-audit")
                o = act("btn-settle")
                assert len(o["versions"][v]["audits"]) == 2
                if v == "v1":
                    assert o["balance"] == 1500 and not o["versions"][v]["certificate"]
                    act("btn-repair")
            assert (
                o["balance"] == 0 and o["versions"]["v2"]["certificate"] and o["closed"]
            )
            cert = o["versions"]["v2"]["certificate"]["id"]
            ledger = o["ledger"]
            for i in range(5):
                o = act("btn-buy")
                assert o["market"]["sales"] == i + 1 and o["id"] == oid
            o = act("btn-reaudit")
            assert (
                o["id"] == oid
                and o["ledger"] == ledger
                and cert == o["versions"]["v2"]["certificate"]["id"]
            )
            m = o["market"]
            print(m, flush=True)
            assert [m[k] for k in ("revenue", "creator", "paid", "reserve")] == [
                5000,
                4000,
                150,
                850,
            ]
            page.locator("#market").get_by_text("收入已资助", exact=False).wait_for()
            page.locator("#market").screenshot(path=str(out / "market.png"))
            url = base + "/api/orders/" + o["id"] + "/export"
            raw = urllib.request.urlopen(url).read()
            (out / "web.json").write_bytes(raw)
            assert m["result"]["accepted"] == 4496 and m["result"]["total"] == 5709
            with (
                closing(sqlite3.connect(d + "/story.db")) as source,
                closing(sqlite3.connect(out / "story.db")) as dest,
            ):
                source.backup(dest)
            subprocess.run(
                [
                    ".venv/bin/python",
                    "-m",
                    "bounty.audit.verify_receipt",
                    out / "web.json",
                ],
                check=True,
            )
            page.reload()
            page.locator("#btn-revoke").wait_for()
            assert m["review"][:12] in page.inner_text("#market")
            rev = act("btn-revoke")
            assert (
                rev["versions"]["v2"]["certificate"]["revoked"]
                and o["ledger"] == rev["ledger"]
            )
            assert rev["market"] == m
            print("PASS", o["id"], o["proposed_weights"])
            b.close()
    finally:
        proc.terminate()
        proc.wait(timeout=5)
