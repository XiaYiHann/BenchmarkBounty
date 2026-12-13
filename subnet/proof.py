"""Verify a portable market receipt and, optionally, a pinned loopback chain.

A signed observation proves what the issuing validator attested. A fresh read
checks the block hashes and present storage on the running development chain.
No wallet, balance changes or extrinsic submissions are used by the reader.
"""

import asyncio
import math
import re
from hashlib import blake2b

import bittensor as bt

from bounty.protocol import canonical, digest
from subnet.localchain import (
    GENESIS,
    LOCAL_IMAGE,
    PROJECT,
    ST,
    check_endpoint,
    request,
    verify_weights,
)
from subnet.market import sign_statement, verify_market, verify_statement
from subnet.tasks import require

FORMAT = "benchmark-bounty/2"
MODE = "single-validator Subtensor development chain, owner-authorized weights"
STEPS = [
    "register_network",
    "local_round_settings",
    "set_subnet_identity",
    "register_miner_1",
    "register_miner_2",
    "register_miner_3",
    "register_miner_4",
    "restore_registration",
    "start_call",
    "development_stake",
    "set_weights",
    "commit_certificate_and_ledger",
]
VECTORS = (
    "Incentive",
    "Emission",
    "Dividends",
    "Consensus",
    "StakeWeight",
    "LastUpdate",
    "Active",
    "ValidatorPermit",
)
STORAGE = (
    "Tempo",
    "FirstEmissionBlockNumber",
    "LastYumaStepBlock",
    "LastEpochBlock",
    "SubnetEpochIndex",
    "SubnetEpochConsensus",
    "NetworkRegistrationAllowed",
    "CommitRevealWeightsEnabled",
    "SubnetworkN",
    "SubnetOwnerHotkey",
    "WeightsVersionKey",
    "SubtokenEnabled",
    *VECTORS,
)


def anchor(doc):
    return blake2b(canonical(doc), digest_size=32).hexdigest()


def roles(doc):
    spec = doc["contract"]
    binding = spec["chain"]
    return {
        doc["validator"]: binding["validator_uid"],
        **{
            hotkey: binding["uid_by_actor"][uid]
            for uid, hotkey in spec["registry"].items()
        },
    }


def targets(doc):
    uids = doc["contract"]["chain"]["uid_by_actor"]
    return {
        uids[slot]: amount for slot, amount in doc["result"]["proposed_weights"].items()
    }


def block_id(tx):
    value = tx["extrinsic_id"]
    require(re.fullmatch(r"[1-9]\d*-\d+", value), "Invalid transaction identifier")
    return int(value.split("-")[0])


def valid_hash(h):
    return isinstance(h, str) and bool(re.fullmatch(r"0x[0-9a-f]{64}", h))


def check_observation(doc, obs):
    spec = doc["contract"]
    require(
        spec["chain"]["genesis"] == GENESIS and valid_hash(obs["read_hash"]),
        "Unexpected chain",
    )
    expected = roles(doc)
    require(
        len(expected) == 5 and obs["uids"] == expected,
        "UID lookup differs from the signed order",
    )
    require(
        obs["hotkeys"] == {str(v): k for k, v in expected.items()},
        "Reverse UID lookup mismatch",
    )
    identity = obs["identity"]
    require(
        identity["subnet_name"] == "Benchmark Bounty"
        and identity["github_repo"] == PROJECT,
        "Subnet identity mismatch",
    )
    value = obs["commitment"]
    require(
        value["info"]["fields"] == [{"BlakeTwo256": "0x" + anchor(doc)}],
        "The commitment is not this signed market",
    )
    require(
        spec["chain"]["registered_at"] <= value["block"] <= obs["read_at"],
        "Invalid commitment timeline",
    )
    weights = verify_weights(
        targets(doc), {int(i): v for i, v in obs["raw_u16"].items()}
    )
    require(obs["normalized"] == weights, "Incorrect normalized weights")
    state = obs["state"]
    require(
        set(state) == set(STORAGE) and state["SubnetOwnerHotkey"] == doc["validator"],
        "Incomplete state or wrong owner",
    )
    require(
        state["SubnetEpochConsensus"] == "Yuma" and state["Tempo"] == 36,
        "Unexpected epoch configuration",
    )
    require(
        state["SubnetworkN"] == 5 and all(len(state[k]) == 5 for k in VECTORS),
        "Wrong metagraph size",
    )
    require(
        state["NetworkRegistrationAllowed"] is True
        and state["SubtokenEnabled"] is True
        and state["CommitRevealWeightsEnabled"] is False,
        "Wrong development settings",
    )
    require(
        all(type(x) is int and x >= 0 for k in VECTORS[:-2] for x in state[k]),
        "Invalid consensus value",
    )
    require(
        all(type(x) is bool for k in VECTORS[-2:] for x in state[k]),
        "Invalid status vector",
    )


def check_epoch(doc, obs):
    """Check this single-validator experiment, keeping the two denominators explicit."""
    state = obs["state"]
    v = doc["contract"]["chain"]["validator_uid"]
    require(
        state["ValidatorPermit"][v]
        and state["Active"][v]
        and state["StakeWeight"][v] > 0,
        "The issuing validator was not active with a permit and stake",
    )
    require(
        state["LastUpdate"][v] < state["LastYumaStepBlock"] <= obs["read_at"],
        "No finalized epoch after setting weights",
    )
    expected = targets(doc)
    require(state["Incentive"][v] == 0, "Validator self-incentive is outside the demo")
    fractions = {}
    for field in ("Incentive", "Emission"):
        values = state[field]
        paid = {uid: x for uid, x in enumerate(values) if uid != v and x}
        require(
            set(paid) == set(expected) and paid,
            f"{field} recipients differ from accepted contributions",
        )
        total = sum(paid.values())
        ratios = {str(uid): value / total for uid, value in paid.items()}
        require(
            all(
                math.isclose(ratios[str(uid)], value, abs_tol=0.0001)
                for uid, value in expected.items()
            ),
            f"{field} split differs from accepted contributions",
        )
        fractions[field] = ratios
    emission = state["Emission"]
    require(emission[v] > 0, "Missing validator emission in the development snapshot")
    return dict(
        block=state["LastYumaStepBlock"],
        miner_incentive=fractions["Incentive"],
        miner_emission_split=fractions["Emission"],
        validator_fraction_of_total_emission=emission[v] / sum(emission),
    )


def check_timeline(doc, obs, heights):
    state = obs["state"]
    binding = doc["contract"]["chain"]
    miners = binding["uid_by_actor"]
    require(
        state["LastUpdate"][binding["validator_uid"]] == heights[-2]
        and obs["commitment"]["block"] == heights[-1],
        "Storage block differs from the transaction",
    )
    require(
        [state["LastUpdate"][miners[str(i)]] for i in range(1, 5)] == heights[3:7],
        "Miner registration blocks differ",
    )
    require(
        heights[-4] <= state["FirstEmissionBlockNumber"] <= obs["read_at"],
        "Emission start did not finalize",
    )


async def observe(client, port, doc, *, height=None):
    """Use one finalized state root throughout each observation."""
    b = doc["contract"]["chain"]
    n = b["netuid"]
    if height is None:
        height = int(await client.finalized_block())
    bh = request(port, "chain_getBlockHash", [height])
    require(valid_hash(bh), "Block hash unavailable")
    expected = roles(doc)

    def q(item, *keys):
        return client.query(item, [n, *keys], block_hash=bh)

    identity, raw, commitment, uids, hotkeys, state = await asyncio.gather(
        client.subnets.subnet_identity(n, block=height),
        q(ST.Weights, b["validator_uid"]),
        q(bt.storage.Commitments.CommitmentOf, doc["validator"]),
        asyncio.gather(*(q(ST.Uids, key) for key in expected)),
        asyncio.gather(*(q(ST.Keys, uid) for uid in expected.values())),
        asyncio.gather(*(q(getattr(ST, k)) for k in STORAGE)),
    )
    actual = {int(i): int(v) for i, v in raw}
    require(len(actual) == len(raw), "Duplicate UID in weight storage")
    obs = dict(
        read_at=height,
        read_hash=bh,
        identity=identity,
        uids=dict(zip(expected, uids, strict=True)),
        hotkeys=dict(zip(map(str, expected.values()), hotkeys, strict=True)),
        commitment=commitment,
        raw_u16={str(i): v for i, v in actual.items()},
        normalized=verify_weights(targets(doc), actual),
        state=dict(zip(STORAGE, state, strict=True)),
    )
    check_observation(doc, obs)
    return obs


def make_proof(key, doc, before, after, tx, runtime, version):
    data = dict(
        binding=doc["contract"]["chain"],
        runtime=runtime,
        image=LOCAL_IMAGE,
        transactions=tx,
        initial=before,
        **after,
        mode=MODE,
        real_tokens=False,
        subnet_name=after["identity"]["subnet_name"],
        weight_version=version,
        commitment_blake2b=anchor(doc),
        receipt_digest=digest(doc),
    )
    return {
        **data,
        "validator_attestation": sign_statement(
            key, dict(format=FORMAT, observation=digest(data))
        ),
    }


def verify_payload(doc):
    if "kind" in doc:
        from subnet.exchange import verify_window

        return verify_window(doc)
    return verify_market(doc)


def verify_bundle(bundle):
    require(
        bundle["format"] == FORMAT and set(bundle) == {"format", "market", "chain"},
        "Unsupported receipt format",
    )
    doc = bundle["market"]
    result = verify_payload(doc)
    proof = bundle["chain"]
    if proof is None:
        require("chain" not in doc["contract"], "Missing local chain evidence")
        return result
    require(doc["contract"].get("chain") == proof["binding"], "Wrong binding")
    data = {k: v for k, v in proof.items() if k != "validator_attestation"}
    signed = verify_statement(doc["validator"], proof["validator_attestation"])
    require(
        signed == dict(format=FORMAT, observation=digest(data)),
        "Altered chain observation",
    )
    require(
        proof["runtime"] == 502
        and proof["mode"] == MODE
        and proof["real_tokens"] is False
        and proof["image"] == LOCAL_IMAGE,
        "Wrong development mode",
    )
    require(
        proof["commitment_blake2b"] == anchor(doc)
        and digest(doc) == proof["receipt_digest"],
        "Market digest mismatch",
    )
    before = proof["initial"]
    for obs in (before, proof):
        check_observation(doc, obs)
        require(
            obs["identity"]["subnet_name"] == proof["subnet_name"], "Identity mismatch"
        )
        require(
            obs["state"]["WeightsVersionKey"] == proof["weight_version"],
            "Wrong weights version",
        )
    tx = proof["transactions"]
    require(
        [x["action"] for x in tx] == STEPS
        and all(valid_hash(t["block_hash"]) for t in tx),
        "Transaction sequence incomplete",
    )
    heights = list(map(block_id, tx))
    require(
        heights == sorted(set(heights))
        and heights[-3] <= proof["binding"]["registered_at"] <= heights[-2],
        "Inconsistent registration or transaction sequence",
    )
    for obs in (before, proof):
        check_timeline(doc, obs, heights)
        if obs["read_at"] in heights:
            require(
                obs["read_hash"] == tx[heights.index(obs["read_at"])]["block_hash"],
                "Conflicting historical block hash",
            )
    require(
        before["raw_u16"] == proof["raw_u16"]
        and before["commitment"] == proof["commitment"],
        "Receipt changed across epochs",
    )
    require(
        proof["read_at"] >= before["read_at"] + before["state"]["Tempo"]
        and proof["state"]["LastYumaStepBlock"] > before["read_at"]
        and proof["state"]["SubnetEpochIndex"] > before["state"]["SubnetEpochIndex"],
        "Missing a full Yuma interval",
    )
    check_epoch(doc, proof)
    return result


async def verify_live(port, bundle, *, archive=False):
    """Read-only. Old state can be pruned even if its block hash remains."""
    verify_bundle(bundle)
    chain = bundle["chain"]
    require(chain is not None, "No chain attached to this offline round")
    endpoint = check_endpoint(port)
    points = {block_id(tx): tx["block_hash"] for tx in chain["transactions"]}
    for obs in (chain["initial"], chain):
        points[obs["read_at"]] = obs["read_hash"]
    async with bt.Client(
        endpoint, fallback_endpoints=[], archive_endpoints=[]
    ) as client:
        require(
            await client.is_fast_blocks()
            and await client.spec_version() == chain["runtime"],
            "Unexpected runtime",
        )
        latest = int(await client.finalized_block())
        require(latest >= max(points), "Chain has not finalized this receipt")
        gate = asyncio.Semaphore(4)

        async def verify_block(num, h):
            async with gate:
                found = await asyncio.to_thread(
                    request, port, "chain_getBlockHash", [num]
                )
            require(found == h, f"Historical block hash differs at {num}")

        await asyncio.gather(
            *(verify_block(h, expected) for h, expected in points.items())
        )
        fresh = await observe(client, port, bundle["market"])
        for name in ("commitment", "raw_u16", "uids", "hotkeys", "identity"):
            require(fresh[name] == chain[name], f"Current storage changed: {name}")
        check_timeline(
            bundle["market"], fresh, [block_id(tx) for tx in chain["transactions"]]
        )
        # A stopped validator may have aged out. Never report an old share as current.
        if fresh["state"]["Active"][chain["binding"]["validator_uid"]]:
            current_epoch = check_epoch(bundle["market"], fresh)
        else:
            current_epoch = None
        # An archive-capable node can additionally reproduce both full state vectors.
        full = 0
        for saved in (chain["initial"], chain):
            try:
                historic = await observe(
                    client, port, bundle["market"], height=saved["read_at"]
                )
            except Exception as err:
                if "state discarded" not in str(err).lower():
                    raise
                continue
            require(
                all(saved[k] == v for k, v in historic.items()),
                "Historical readback differs",
            )
            full += 1
        decoded = []
        if archive:
            from subnet.calls import inspect_calls

            require(
                full == 2, "An archive node with both historical states is required"
            )
            decoded = await inspect_calls(client, bundle)
        return dict(
            decoded_extrinsics=decoded,
            finalized=fresh["read_at"],
            netuid=chain["binding"]["netuid"],
            read_hash=fresh["read_hash"],
            historical_hashes_checked=len(points),
            historical_states_checked=full,
            current_epoch=current_epoch,
            current_observation=fresh,
            mode="live loopback read only",
        )
