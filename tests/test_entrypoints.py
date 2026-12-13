"""Root commands remain runnable outside the checkout's working directory."""

import json
import subprocess
import sys

import pytest

from bounty.protocol import ROOT


@pytest.mark.parametrize(
    "script",
    ["desk.py", "vsr_data.py", "vsr_trial.py", "competition.py", "verify_receipt.py"],
)
def test_cli_help(script, tmp_path):
    proc = subprocess.run(
        [sys.executable, str(ROOT / script), "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
        timeout=35,
    )
    assert script in proc.stdout and "--help" in proc.stdout


def test_trial_and_verifier_share_file_format(tmp_path):
    output = tmp_path / "signed.json"
    for script, args in [
        ("vsr_trial.py", ["--receipt", str(output)]),
        ("verify_receipt.py", [str(output)]),
    ]:
        completed = subprocess.run(
            [sys.executable, str(ROOT / script), *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=75,
        )
        assert json.loads(completed.stdout)
    assert output.is_file()
