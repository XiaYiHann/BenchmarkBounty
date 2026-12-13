"""Check the two UI entry points and the package-based CLI tools."""

import json
import subprocess
import sys

import pytest

from bounty.protocol import ROOT


def run_module(module, *args):
    return subprocess.run(
        [sys.executable, "-m", module, *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
        timeout=75,
    ).stdout


def test_desk_launcher_from_another_directory(tmp_path):
    result = subprocess.run(
        [sys.executable, str(ROOT / "desk.py"), "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
        timeout=35,
    )
    assert "desk.py" in result.stdout and "--port" in result.stdout


@pytest.mark.parametrize(
    "module",
    [
        "bounty.math500.vsr_data",
        "bounty.orders.vsr_trial",
        "bounty.orders.competition",
        "bounty.audit.verify_receipt",
    ],
)
def test_help(module):
    assert "--help" in run_module(module, "--help")


@pytest.mark.parametrize(
    "module",
    [
        "bounty.orders.example",
        "bounty.math500.vsr",
        "bounty.math500.worked_examples",
    ],
)
def test_json_tools(module):
    assert json.loads(run_module(module))


def test_trial_and_verifier_share_file_format(tmp_path):
    output = tmp_path / "signed.json"
    assert json.loads(run_module("bounty.orders.vsr_trial", "--receipt", output))
    assert json.loads(run_module("bounty.audit.verify_receipt", output))
