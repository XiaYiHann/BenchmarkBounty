"""Shared deterministic workload definition. This module has no ML dependencies."""

import json
from hashlib import sha256
from pathlib import Path

PREFIX = 32
SIZE = 8
RELEASES = 8
SCHEDULES = ("round_robin", "serial")
ROOT = Path(__file__).resolve().parents[2]


def fingerprint(b):
    return sha256(b).hexdigest()


def prompt(seq):
    return f"Write a practical explanation of how to manage queue number {seq:04d} at a small cafe. Use at least sixty words."


def policy_order(group):
    return SCHEDULES if group % 2 == 0 else SCHEDULES[::-1]


def tokens_hash(values):
    return fingerprint(json.dumps(values, separators=(",", ":")).encode("ascii"))


def median8(values):
    if len(values) != 8 or not all(type(v) is int and v > 0 for v in values):
        raise ValueError("Eight positive microsecond measurements required")
    a = sorted(values)
    return (a[3] + a[4]) / 2
