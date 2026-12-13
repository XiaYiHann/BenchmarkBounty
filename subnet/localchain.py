"""Disposable Subtensor localnet integration for Benchmark Bounty.

Only the pinned local development genesis and a loopback port are supported.
All wallets use Substrate's public development accounts or ephemeral keys.
There is no wallet path, remote endpoint, or live-network mode.
"""

import asyncio
import http.client
import json
import math
from hashlib import blake2b
from types import SimpleNamespace

import bittensor as bt

from bounty.protocol import canonical
from subnet.tasks import require

GENESIS = "0x200021ae80ab9a7b0865522207969eccce83d3a22b982533dbd66d756c333028"
LOCAL_IMAGE = "ghcr.io/raofoundation/subtensor-localnet@sha256:f5f286aaf88edeee7af2d569de61aafb59712f37ae9d3b81c05a245cd4a38a93"
PROJECT = "https://github.com/XiaYiHann/BenchmarkBounty"
ST = bt.storage.SubtensorModule


def request(port, method, params):
    require(
        type(port) is int and 1024 <= port <= 65535, "Use a loopback development port"
    )
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=12)
    try:
        connection.request(
            "POST",
            "/",
            json.dumps(dict(jsonrpc="2.0", id=1, method=method, params=params)),
            {"Content-Type": "application/json"},
        )
        reply = connection.getresponse()
        require(reply.status == 200, "Local RPC not reachable")
        response = json.loads(reply.read(131072))
        require(
            response.get("id") == 1 and "result" in response, "Invalid local RPC result"
        )
        return response["result"]
    finally:
        connection.close()


def check_endpoint(port):
    require(
        request(port, "system_chainType", []) == "Local",
        "Only a local development chain is supported",
    )
    require(
        request(port, "system_chain", []) == "Bittensor",
        "Expected a local Bittensor chain",
    )
    require(
        request(port, "chain_getBlockHash", [0]) == GENESIS,
        "Not the pinned development genesis",
    )
    return f"ws://127.0.0.1:{port}"


def wallet(name, hot):
    require(
        name in {"Alice", "Bob", "Charlie", "Dave", "Eve"},
        "Only public development identities",
    )
    cold = bt.sp_core.Keypair.create_from_uri("//" + name)
    return SimpleNamespace(coldkey=cold, coldkeypub=cold.public_only(), hotkey=hot)


def verify_weights(proposed, actual):
    require(
        proposed and all(type(x) is int and 0 < x <= 65535 for x in actual.values()),
        "Invalid chain weight",
    )
    require(
        set(proposed) == set(actual) and all(v > 0 for v in actual.values()),
        "Weight recipients differ",
    )
    total = sum(actual.values())
    require(
        all(
            math.isclose(actual[uid] / total, w, abs_tol=0.0001)
            for uid, w in proposed.items()
        ),
        "The observed weights differ from the budget-normalized contributions",
    )
    return {str(i): val / total for i, val in actual.items()}


async def next_snapshot(client, port, doc, previous=None):
    """Wait for an actual Yuma pass after enrollment or the previous observation.

    Registration grows SubnetworkN immediately. StakeWeight can still describe
    the previous epoch. Never pad the vector or relax historical checks.
    """
    from subnet.proof import observe

    binding = doc["contract"]["chain"]
    boundary = binding["registered_at"] if previous is None else previous["read_at"]
    earliest = boundary + (1 if previous is None else previous["state"]["Tempo"] + 1)
    async with asyncio.timeout(90):
        while True:
            height = int(await client.finalized_block())
            if height >= earliest:
                step = await client.query(
                    ST.LastYumaStepBlock, [binding["netuid"]], block=height
                )
                if step is not None and int(step) > boundary:
                    return await observe(client, port, doc, height=height)
            await asyncio.sleep(0.6)


class LocalChain:
    def __init__(self, port, key):
        self.port = port
        self.key = key
        self.owner = wallet("Alice", key)
        self.tx = []
        self.c = None

    async def __aenter__(self):
        endpoint = check_endpoint(self.port)
        self.c = bt.Client(endpoint, fallback_endpoints=[], archive_endpoints=[])
        await self.c.__aenter__()
        try:
            require(await self.c.is_fast_blocks(), "Expected the fast runtime")
            require(
                await self.c.query(bt.storage.Sudo.Key)
                == self.owner.coldkey.ss58_address,
                "Development authority mismatch",
            )
            self.runtime = int(await self.c.spec_version())
            print(
                "Pinned local Subtensor",
                self.runtime,
                "finalized",
                await self.c.finalized_block(),
                flush=True,
            )
        except BaseException:
            await self.c.close()
            raise
        return self

    async def __aexit__(self, *exc):
        await self.c.close()

    def note(self, name, r):
        if not r.success:
            raise RuntimeError(f"Local {name} failed: {r.message} {r.error}")
        require(r.block_hash and r.extrinsic_id, "No included transaction")
        self.tx.append(
            dict(
                action=name,
                block_hash=str(r.block_hash),
                extrinsic_id=str(r.extrinsic_id),
            )
        )
        print("Included", name, r.extrinsic_id, flush=True)

    async def admin(self, name, calls):
        # Development authority only. This affects a disposable chain, including
        # its global rate limits. No permits, weights or consensus values are injected.
        group = [
            await self.c.compose(bt.calls.Sudo.sudo(call=await self.c.compose(x)))
            for x in calls
        ]
        r = await self.c.submit_call(
            bt.calls.Utility.batch_all(calls=group),
            self.owner,
            wait_for_finalization=True,
        )
        self.note(name, r)
        if any("Sudid" in str(e) and "Err" in str(e) for e in r.events):
            raise RuntimeError(f"Local settings rejected: {r.events}")

    async def register(self, peers):
        c = self.c
        A = bt.calls.AdminUtils
        before = {x.netuid for x in await c.subnets.all()}
        print(
            "Local registration price in dev units",
            str(await c.subnets.subnet_registration_cost()),
            flush=True,
        )
        r = await c.execute(
            bt.intents.RegisterSubnet(hotkey_ss58=self.key.ss58_address),
            self.owner,
            wait_for_finalization=True,
        )
        self.note("register_network", r)
        n = int(r.data["netuid"])
        require(n not in before and n > 1, "Need a fresh development subnet")
        require(
            await c.query(ST.SubnetOwnerHotkey, [n]) == self.key.ss58_address,
            "Subnet ownership mismatch",
        )
        print("Fresh local netuid", n, flush=True)
        await self.admin(
            "local_round_settings",
            [
                bt.calls.Balances.force_set_balance(
                    who=self.key.ss58_address, new_free=100 * 10**9
                ),
                A.sudo_set_admin_freeze_window(window=0),
                A.sudo_set_tx_rate_limit(tx_rate_limit=0),
                A.sudo_set_owner_hparam_rate_limit(epochs=0),
                A.sudo_set_min_difficulty(netuid=n, min_difficulty=1),
                A.sudo_set_difficulty(netuid=n, difficulty=1),
                A.sudo_set_network_pow_registration_allowed(
                    netuid=n, registration_allowed=True
                ),
                A.sudo_set_network_registration_allowed(
                    netuid=n, registration_allowed=False
                ),
                A.sudo_set_max_registrations_per_block(
                    netuid=n, max_registrations_per_block=10
                ),
                A.sudo_set_min_allowed_weights(netuid=n, min_allowed_weights=1),
                A.sudo_set_weights_set_rate_limit(netuid=n, weights_set_rate_limit=0),
                A.sudo_set_commit_reveal_weights_enabled(netuid=n, enabled=False),
                A.sudo_set_tempo(netuid=n, tempo=36),
            ],
        )
        require(
            not await c.subnets.commit_reveal_enabled(n),
            "Local direct weight mode unavailable",
        )
        r = await c.execute(
            bt.intents.SetSubnetIdentity(
                netuid=n,
                subnet_name="Benchmark Bounty",
                github_repo=PROJECT,
                description="Community benchmark certification and audit incentives",
            ),
            self.owner,
            wait_for_finalization=True,
        )
        self.note("set_subnet_identity", r)
        for uid, name in zip(
            ("1", "2", "3", "4"), ("Bob", "Charlie", "Dave", "Eve"), strict=True
        ):
            hot = peers[uid]["hotkey"]
            participant = wallet(
                name,
                bt.sp_core.Keypair(ss58_address=hot, crypto_type=bt.CRYPTO_SR25519),
            )
            intent = await c.mine_pow_registration(
                n,
                hot,
                participant.coldkey.ss58_address,
                workers=1,
                max_seconds=30,
                backend="cpu",
            )
            r = await c.execute(intent, participant, wait_for_finalization=True)
            self.note("register_miner_" + uid, r)
        # Registration must reopen after the PoW-only enrollment window. The
        # runtime excludes registration-disabled subnets from emission sharing.
        await self.admin(
            "restore_registration",
            [
                A.sudo_set_network_registration_allowed(
                    netuid=n, registration_allowed=True
                )
            ],
        )
        require(
            await c.query(ST.NetworkRegistrationAllowed, [n]),
            "Development registration did not reopen",
        )
        r = await c.execute(
            bt.intents.StartCall(netuid=n), self.owner, wait_for_finalization=True
        )
        self.note("start_call", r)
        # Fake units from Alice's public development allocation. The local
        # fast runtime has no public mempool or economically valuable tokens.
        r = await c.execute(
            bt.intents.AddStake(
                self.key.ss58_address, n, 1000, slippage_protection=False
            ),
            self.owner,
            shielded=False,
            wait_for_finalization=True,
        )
        self.note("development_stake", r)
        self.n = n
        block = await c.finalized_block()
        uids = await self.bindings(peers, block)
        self.binding = dict(
            network="local",
            genesis=GENESIS,
            netuid=n,
            registered_at=block,
            uid_by_actor=uids,
            validator_uid=int(
                await c.query(ST.Uids, [n, self.key.ss58_address], block=block)
            ),
        )
        require(
            self.binding["validator_uid"] not in uids.values(),
            "Validator is also a miner",
        )
        print("Registered", self.binding, flush=True)
        return self.binding

    async def bindings(self, peers, block):
        values = await asyncio.gather(
            *(
                self.c.query(ST.Uids, [self.n, p["hotkey"]], block=block)
                for p in peers.values()
            )
        )
        require(
            None not in values and len(set(values)) == 4,
            "Unregistered or duplicate miner",
        )
        return {uid: int(pos) for uid, pos in zip(peers, values, strict=True)}

    async def publish(self, doc, peers):
        from subnet.proof import make_proof, verify_payload

        result = verify_payload(doc)
        n = self.n
        require(
            doc["contract"]["chain"] == self.binding,
            "Market is bound to a different subnet",
        )
        current = await self.bindings(peers, await self.c.finalized_block())
        require(
            current == self.binding["uid_by_actor"],
            "Re-registration changed the UID map",
        )
        weights = {
            current[uid]: float(w) for uid, w in result["proposed_weights"].items()
        }
        key = int(await self.c.query(ST.WeightsVersionKey, [n]))
        print("Submitting contribution weights", weights, flush=True)
        r = await self.c.execute(
            bt.intents.SetWeights(netuid=n, weights=weights, version_key=key),
            self.owner,
            wait_for_finalization=True,
        )
        self.note("set_weights", r)
        anchor = blake2b(canonical(doc), digest_size=32).digest()
        call = bt.calls.Commitments.set_commitment(
            netuid=n, info={"fields": [[{"BlakeTwo256": anchor}]]}
        )
        ack = await self.c.submit_call(
            call, self.owner, signer="hotkey", wait_for_finalization=True
        )
        self.note("commit_certificate_and_ledger", ack)
        before = await next_snapshot(self.c, self.port, doc)
        after = await next_snapshot(self.c, self.port, doc, before)
        print(
            "Finalized readback",
            after["read_at"],
            after["identity"]["subnet_name"],
            after["raw_u16"],
            "incentive",
            after["state"]["Incentive"],
            "emission",
            after["state"]["Emission"],
            flush=True,
        )
        return make_proof(self.key, doc, before, after, self.tx, self.runtime, key)
