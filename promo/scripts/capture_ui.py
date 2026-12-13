"""Read the dark Explorer locally. No publishing, claiming or chain writes."""
from pathlib import Path
import shutil
import tempfile

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "render-work"
URL = "http://127.0.0.1:8519/"
NAMES = ("market", "infra-v1", "infra-v2", "bounties", "yuma")


def capture(dest):
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome", args=["--no-proxy-server"])
        page = chrome.new_page(viewport={"width": 1440, "height": 900},
                               device_scale_factor=2, locale="zh-CN",
                               color_scheme="dark", reduced_motion="reduce")
        page.set_default_timeout(8000)
        page.goto(URL, wait_until="networkidle")

        def snap(name, *markers):
            for text in markers:
                page.wait_for_function("s => document.body.innerText.includes(s)", arg=text)
            page.evaluate("document.fonts.ready")
            page.evaluate("window.scrollTo({top:0, behavior:'instant'})")
            page.mouse.move(2, 2)
            page.wait_for_timeout(350)
            bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
            if bg != "rgb(11, 15, 23)":
                raise RuntimeError(f"Expected dark Explorer, found {bg}")
            page.screenshot(path=dest / f"{name}.png", full_page=True,
                            animations="disabled", scale="device")
            print(name, page.evaluate("document.documentElement.scrollHeight"), bg, flush=True)

        snap("market", "推理时限交付评测", "查看认证与对比", "待覆盖")
        page.get_by_role("button", name="查看认证与对比").first.click()
        snap("infra-v1", "v1 判定胜者", "64 / 64", "32 / 64")
        page.get_by_role("button", name="v2 交满").click()
        snap("infra-v2", "0 / 64", "31 / 64")
        page.locator('button[data-tab="bounties"]').click()
        snap("bounties", "认领此任务", "MATH-500", "独立复核")
        page.locator('button[data-tab="verify"]').click()
        snap("yuma", "NetUID 4", "NetUID 6", "NetUID 3", "#4243", "#4704", "#752")
        chrome.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        stage = Path(tmp)
        capture(stage)
        for base in (ROOT, WORK):
            target = base / "public/captures"
            target.mkdir(parents=True, exist_ok=True)
            for key in NAMES:
                shutil.copyfile(stage / f"{key}.png", target / f"{key}.png")
