"""Regression for reading a fresh subnet just before its first complete Yuma step."""

import asyncio
from copy import deepcopy

import pytest

from bounty.protocol import ROOT
from subnet import localchain, proof
from subnet.audit import load


def test_initial_observation_waits_for_registration_to_reach_yuma(monkeypatch):
    # On the fast runtime, a local subnet had four registrations at #10142.
    # The fifth registered at #10146. The commitment finalized at #10176.
    # Only StakeWeight still had four entries until #10178.
    sample = load(ROOT / "evidence" / "settlement", "v2.json")
    doc = sample["market"]
    binding = doc["contract"]["chain"]
    # Shift the observed timing relative to the signed fixture's registration.
    origin = binding["registered_at"]
    observed = []

    class Reader:
        def __init__(self):
            self.blocks = iter(
                [origin + 13, origin + 15, origin + 51, origin + 52, origin + 53]
            )

        async def finalized_block(self):
            return next(self.blocks)

        async def query(self, item, keys, *, block):
            assert item == localchain.ST.LastYumaStepBlock and keys == [
                binding["netuid"]
            ]
            if block < origin + 15:
                return origin - 21
            if block < origin + 53:
                return origin + 15
            return origin + 53

    async def snapshot(client, port, contract, *, height=None):
        h = height if height is not None else await client.finalized_block()
        observed.append(h)
        source = deepcopy(sample["chain"]["initial"])
        source["read_at"] = h
        if h < origin + 15:
            source["state"]["StakeWeight"] = [0] * 4
        proof.check_observation(contract, source)
        return source

    async def tick(seconds):
        pass

    monkeypatch.setattr(proof, "observe", snapshot)
    monkeypatch.setattr(asyncio, "sleep", tick)
    client = Reader()
    before = asyncio.run(localchain.next_snapshot(client, 19644, doc))
    asyncio.run(localchain.next_snapshot(client, 19644, doc, before))
    assert observed == [origin + 15, origin + 53]


def test_truncated_historical_stake_is_still_invalid():
    base = load(ROOT / "evidence" / "settlement", "v2.json")
    snapshot = base["chain"]["initial"]
    snapshot["state"]["StakeWeight"].pop()
    with pytest.raises(ValueError, match="Wrong metagraph size"):
        proof.check_observation(base["market"], snapshot)
