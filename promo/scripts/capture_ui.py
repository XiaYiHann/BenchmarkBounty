"""Capture the real local desk in an isolated Chrome profile."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
dest = root / "public/captures"
dest.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", args=["--no-proxy-server"])
    page = browser.new_page(viewport={"width":1440, "height":900}, device_scale_factor=2,
                            reduced_motion="reduce")
    page.goto("http://127.0.0.1:8519/", wait_until="networkidle")

    def click(label):
        page.get_by_role("button", name=label).first.click()

    def snap(name):
        page.wait_for_load_state("networkidle")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(400)
        page.screenshot(path=dest / (name+".png"), full_page=True, animations="disabled")
        print(name, flush=True)

    snap("infra1")
    click("v2 交满")
    snap("infra2")
    click("案例 B")
    snap("math")
    click("案例 A")
    click("要求业务实证")
    snap("utility")
    click("代码工程")
    snap("coding")
    click("03 多进程")
    snap("subnet")
    click("01 发现")
    click("案例 B")
    click("一键复跑完整")
    page.get_by_text("v2 限定证书已签发", exact=False).first.wait_for(timeout=60000)
    snap("receipt")
    browser.close()
shutil.copytree(dest, root/"render-work/public/captures", dirs_exist_ok=True)
