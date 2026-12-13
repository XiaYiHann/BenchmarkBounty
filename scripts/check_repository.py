"""Check the public entry points against Git or an extracted source archive."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DELIVERABLES = (
    "README.md",
    "PROPOSAL.md",
    "evidence/demo/README.md",
    "evidence/demo/replay.json",
    "pitch/Benchmark-Bounty-Track1.pdf",
    "promo/Benchmark-Bounty.mp4",
    "subnet/demo.py",
    "start.sh",
)


def main():
    if (ROOT / ".git").exists():
        paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode()
        files = {ROOT / name for name in paths.split("\0") if name}
    else:
        files = {
            p
            for p in ROOT.rglob("*")
            if p.is_file()
            and not any(
                part.startswith(".") or part == "node_modules"
                for part in p.relative_to(ROOT).parts
            )
        }
    dirs = {
        parent for p in files for parent in p.parents if parent.is_relative_to(ROOT)
    }
    issues = []
    for name in DELIVERABLES:
        path = ROOT / name
        if path not in files or not path.is_file() or not path.stat().st_size:
            issues.append(f"Missing deliverable {name}")
    for path in files:
        if path.name == "AGENTS.md" or path.relative_to(ROOT).parts[0] in (
            ".scratch",
            ".venv",
            ".local",
        ):
            issues.append(f"Private file in release {path.relative_to(ROOT)}")
        if path.suffix != ".md" or not path.is_file():
            continue
        for raw in re.findall(r"\]\(([^ )]+)", path.read_text(encoding="utf-8")):
            url = urlsplit(raw)
            if url.scheme or url.netloc or not url.path:
                continue
            link = (path.parent / unquote(url.path)).resolve()
            if link not in files | dirs or not link.exists():
                issues.append(f"{path.relative_to(ROOT)} -> {raw}")
    if issues:
        raise SystemExit("\n".join(sorted(issues)))
    print(f"PASS {len(DELIVERABLES)} deliverables and relative Markdown links")


if __name__ == "__main__":
    main()
