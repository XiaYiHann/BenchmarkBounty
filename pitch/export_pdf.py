"""Export the self-contained Remotion slides locally with Playwright and Chrome."""

import argparse
import io
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "remotion" / "Benchmark-Bounty.html"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, default=ROOT / "Benchmark-Bounty-Track1.pdf"
    )
    parser.add_argument(
        "--browser",
        default="chrome",
        help="Chrome channel, or chromium for the Playwright browser",
    )
    args = parser.parse_args()
    if not HTML.is_file():
        parser.error("First run npm ci and npm run build in pitch/remotion.")
    if args.out.exists():
        parser.error("Use a fresh output path.")
    with sync_playwright() as p:
        chromium = p.chromium.launch(
            **({} if args.browser == "chromium" else {"channel": args.browser})
        )
        try:
            context = chromium.new_context(
                offline=True, viewport={"width": 1280, "height": 720}
            )
            page = context.new_page()
            failures = []
            page.on("pageerror", lambda exc: failures.append(str(exc)))
            page.on(
                "request",
                lambda req: (
                    failures.append(req.url)
                    if req.url.startswith(("https:", "http:"))
                    else None
                ),
            )
            page.goto(HTML.as_uri() + "?print", wait_until="domcontentloaded")
            page.wait_for_selector('html[data-print-ready="true"]')
            page.emulate_media(media="print")
            page.evaluate("document.fonts.ready")
            pages = page.locator(".print-slide")
            if pages.count() != 7:
                raise ValueError("Expected seven slides")
            for i, slide in enumerate(pages.all(), 1):
                if (
                    slide.get_attribute("data-slide") != str(i)
                    or len(slide.inner_text()) < 48
                ):
                    raise ValueError(f"Invalid slide {i}")
            if failures:
                raise RuntimeError(failures)
            # Print one final frame at a time. A single multipage print can
            # crop distant Remotion layers when Chromium virtualizes them.
            doc = PdfWriter()
            doc.add_metadata(
                {"/Title": "Benchmark Bounty · Track 1", "/Author": "EthanXIA"}
            )
            page.add_style_tag(
                content=".print-slide{break-after:auto!important;page-break-after:auto!important}"
            )
            for i in range(1, 8):
                page.evaluate(
                    """n=>document.querySelectorAll('.print-slide').forEach(el=>{
                    el.style.display=Number(el.dataset.slide)===n?'block':'none'
                })""",
                    i,
                )
                page.wait_for_timeout(200)
                page.evaluate("document.fonts.ready")
                data = page.pdf(
                    prefer_css_page_size=True,
                    print_background=True,
                    display_header_footer=False,
                )
                one = PdfReader(io.BytesIO(data))
                if len(one.pages) != 1:
                    raise ValueError(f"Unexpected page overflow on {i}")
                doc.add_page(one.pages[0])
            if failures:
                raise RuntimeError(failures)
            with args.out.open("xb") as stream:
                doc.write(stream)
            print(
                f"{pages.count()} slides, {args.out.stat().st_size:,} bytes, no remote requests"
            )
        finally:
            chromium.close()


if __name__ == "__main__":
    main()
