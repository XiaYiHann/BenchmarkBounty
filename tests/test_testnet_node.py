"""Standalone multi-host TCP node & Bittensor Testnet integration tests.

Tests real multi-process standalone TCP HTTP miner daemons + validator CLI
verified with `subnet.proof`, hard mainnet refusal guards, signed endpoint
announcement encoding/decoding/discovery, preflight diagnostics, live UID
remapping, direct & commit-reveal weight publishing, Affine-style UID-0 burn
fallback, and read-only Testnet receipt verification — all validated against
real `bittensor 11.3.11` types and signatures, with zero mainnet traffic and
zero writes outside `tmp_path`.
"""

from __future__ import annotations

import asyncio
import http.client
import json
import os
import signal
import subprocess
import sys
import time
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit

import bittensor as bt
import pytest
from bittensor.intents.commitments import commitment_info
from bittensor.intents.weights import normalize as normalize_u16

from bounty.protocol import canonical, digest
from subnet import market, node, proof, tasks, testnet, transport
from subnet.localchain import ST

ROOT = Path(__file__).resolve().parents[1]
FAKE_TESTNET_GENESIS = "0x" + "ab" * 32


def _make_wallet(tmp_path: Path, name: str, hotkey: str) -> bt.Wallet:
    w = bt.Wallet(name=name, hotkey=hotkey, path=str(tmp_path))
    w.create_new_coldkey(use_password=False, overwrite=True, suppress=True)
    w.create_new_hotkey(use_password=False, overwrite=True, suppress=True)
    return w


def _http_get(url: str, path: str, timeout: float = 5.0) -> tuple[int, str, bytes]:
    parts = urlsplit(url)
    conn = http.client.HTTPConnection(parts.hostname, parts.port, timeout=timeout)
    try:
        conn.request("GET", path)
        resp = conn.getresponse()
        return resp.status, resp.getheader("Content-Type", ""), resp.read()
    finally:
        conn.close()


def _wait_ready(ready_file: Path, proc: subprocess.Popen, timeout: float = 20.0) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
            raise RuntimeError(f"Miner exited early ({proc.returncode}): {stderr}")
        if ready_file.exists() and ready_file.stat().st_size > 0:
            try:
                return json.loads(ready_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        time.sleep(0.05)
    raise TimeoutError(f"Timed out waiting for {ready_file}")


class FakeTestnetClient:
    """In-memory Bittensor v11 async Client fake using real SDK dataclasses & intents."""

    def __init__(
        self,
        *,
        genesis_hash: str = FAKE_TESTNET_GENESIS,
        netuid: int = 42,
        subnet_exists: bool = True,
        commit_reveal: bool = False,
        weights_version_key: int = 7,
        block: int = 1000,
    ):
        self.genesis_hash = genesis_hash
        self.netuid = netuid
        self.subnet_exists = subnet_exists
        self.commit_reveal = commit_reveal
        self.weights_version_key = weights_version_key
        self._block = block
        self._block_hashes: dict[int, str] = {
            0: genesis_hash,
            block: "0x" + f"{block:064x}",
        }
        self._balances_tao: dict[str, float] = {}
        self._neurons: list[bt.MetagraphNeuron] = []
        self._commitments: dict[tuple[int, str], dict] = {}
        self._weights: dict[tuple[int, int], list[tuple[int, int]]] = {}
        self._timelocked_commits: dict[int, dict[int, list[tuple[str, int, str, int]]]] = {}
        self.executed_intents: list[bt.Intent] = []
        self.submitted_calls: list[tuple[Any, str | None]] = []

        self._substrate = SimpleNamespace(block_hash=self._get_block_hash)
        self.balances = SimpleNamespace(get=self._get_balance)
        self.weights = SimpleNamespace(
            timelocked_weight_commits=self._get_timelocked_weight_commits
        )
        self.subnets = SimpleNamespace(
            metagraph=self._get_metagraph,
            commitments=self._get_commitments,
            commit_reveal_enabled=self._get_commit_reveal_enabled,
        )

    def set_balance(self, ss58: str, tao: float) -> None:
        self._balances_tao[ss58] = float(tao)

    def add_neuron(
        self,
        *,
        uid: int,
        hotkey: str,
        coldkey: str,
        stake_tao: float = 0.0,
        validator_permit: bool = False,
        active: bool = True,
        axon: str | None = None,
        commitment_fields: list | None = None,
        commitment_block: int | None = None,
    ) -> None:
        c_obj = None
        if commitment_fields is not None:
            c_block = self._block if commitment_block is None else commitment_block
            self._commitments[(self.netuid, hotkey)] = dict(
                block=c_block, deposit=0, info=dict(fields=commitment_fields)
            )
            c_obj = self._to_neuron_commitment(hotkey, uid, self._commitments[(self.netuid, hotkey)])
        neuron = bt.MetagraphNeuron(
            uid=uid,
            hotkey=hotkey,
            coldkey=coldkey,
            active=active,
            validator_permit=validator_permit,
            last_update=self._block - 5,
            block_at_registration=100,
            rank=0.0,
            trust=0.0,
            consensus=0.0,
            incentive=0.0,
            dividends=0.0,
            pruning_score=0.0,
            emission=bt.Balance.from_tao(0),
            alpha_stake=bt.Balance.from_tao(stake_tao),
            tao_stake=bt.Balance.from_tao(0),
            total_stake=bt.Balance.from_tao(stake_tao),
            axon=axon,
            identity=None,
            commitment=c_obj,
        )
        self._neurons = [n for n in self._neurons if n.uid != uid]
        self._neurons.append(neuron)
        self._neurons.sort(key=lambda n: n.uid)

    def _to_neuron_commitment(
        self, hotkey: str, uid: int | None, rec: dict
    ) -> bt.NeuronCommitment:
        fields = list((rec.get("info") or {}).get("fields") or [])
        text = testnet.decode_commitment_text(rec) or ""
        return bt.NeuronCommitment(
            hotkey=hotkey,
            netuid=self.netuid,
            uid=uid,
            block=int(rec["block"]),
            queried_block=self._block,
            deposit=bt.Balance.from_rao(int(rec.get("deposit", 0))),
            data=text,
            encrypted=False,
            reveal_round=None,
            revealed=[],
            fields=fields,
        )

    async def finalized_block(self) -> int:
        return self._block

    async def _get_block_hash(self, block: int | None = None) -> str:
        num = self._block if block is None else int(block)
        return self._block_hashes.setdefault(num, "0x" + f"{num:064x}")

    async def _get_balance(self, address: str, block: int | None = None) -> bt.Balance:
        return bt.Balance.from_tao(self._balances_tao.get(address, 0.0))

    async def _get_commit_reveal_enabled(
        self, netuid: int, block: int | None = None
    ) -> bool:
        return self.commit_reveal if netuid == self.netuid else False

    async def _get_timelocked_weight_commits(
        self, netuid: int, mechid: int = 0, block: int | None = None
    ) -> dict[int, list[dict]]:
        by_epoch = self._timelocked_commits.get(netuid, {})
        return {
            epoch: [
                {
                    "hotkey": hk,
                    "commit_block": cblock,
                    "ciphertext": cipher,
                    "reveal_round": rround,
                }
                for hk, cblock, cipher, rround in entries
            ]
            for epoch, entries in by_epoch.items()
        }

    async def query_map(
        self,
        item: Any,
        params: list | None = None,
        *,
        block: int | None = None,
    ) -> list[tuple[Any, Any]]:
        params = params or []
        if item == ST.TimelockedWeightCommits and params:
            return list(self._timelocked_commits.get(params[0], {}).items())
        return []

    async def _get_commitments(
        self, netuid: int, block: int | None = None
    ) -> dict[str, bt.NeuronCommitment]:
        uid_by_hk = {n.hotkey: n.uid for n in self._neurons}
        out: dict[str, bt.NeuronCommitment] = {}
        for (n, hk), rec in self._commitments.items():
            if n == netuid:
                out[hk] = self._to_neuron_commitment(hk, uid_by_hk.get(hk), rec)
        return out

    async def _get_metagraph(
        self, netuid: int, block: int | None = None, *, commitments: bool = True
    ) -> bt.Metagraph | None:
        if not self.subnet_exists or netuid != self.netuid:
            return None
        commit_by_uid: dict[int, bt.NeuronCommitment] = {}
        refreshed_neurons: list[bt.MetagraphNeuron] = []
        for n in self._neurons:
            rec = self._commitments.get((netuid, n.hotkey))
            nc = (
                self._to_neuron_commitment(n.hotkey, n.uid, rec)
                if (commitments and rec is not None)
                else None
            )
            if nc is not None:
                commit_by_uid[n.uid] = nc
            refreshed_neurons.append(
                bt.MetagraphNeuron(**{**n.__dict__, "commitment": nc})
            )
        owner = refreshed_neurons[0] if refreshed_neurons else None
        return bt.Metagraph(
            netuid=netuid,
            mechid=0,
            name="Benchmark Bounty Testnet",
            symbol="BB",
            block=self._block,
            tempo=360,
            last_step=self._block - 10,
            blocks_since_last_step=10,
            owner_hotkey=owner.hotkey if owner else "",
            owner_coldkey=owner.coldkey if owner else "",
            network_registered_at=1,
            num_uids=len(refreshed_neurons),
            max_uids=256,
            price=1.0,
            moving_price=1.0,
            identity={"subnet_name": "Benchmark Bounty"},
            neurons=refreshed_neurons,
            commitments=commit_by_uid,
            unregistered_commitments={},
            raw={},
        )

    async def query(
        self,
        item: Any,
        params: list | None = None,
        *,
        block: int | None = None,
        block_hash: str | None = None,
    ) -> Any:
        params = params or []
        if item == bt.storage.System.BlockHash:
            return await self._get_block_hash(params[0])
        if item == ST.NetworksAdded:
            return self.subnet_exists and params[0] == self.netuid
        if item == ST.WeightsVersionKey:
            return self.weights_version_key if params[0] == self.netuid else 0
        if item == ST.Uids:
            n, hk = params
            if n != self.netuid:
                return None
            for neuron in self._neurons:
                if neuron.hotkey == hk:
                    return neuron.uid
            return None
        if item == ST.Keys:
            n, uid = params
            if n != self.netuid:
                return None
            for neuron in self._neurons:
                if neuron.uid == uid:
                    return neuron.hotkey
            return None
        if item == bt.storage.Commitments.CommitmentOf:
            n, hk = params
            return deepcopy(self._commitments.get((n, hk)))
        if item == ST.Weights:
            n, uid = params
            return list(self._weights.get((n, uid), []))
        if item == ST.TimelockedWeightCommits:
            n = params[0]
            return list(self._timelocked_commits.get(n, []))
        return None

    async def execute(
        self, intent: bt.Intent, wallet: Any, **kwargs: Any
    ) -> bt.ExtrinsicResult:
        self.executed_intents.append(intent)
        self._block += 1
        bh = await self._get_block_hash(self._block)
        hk = wallet.hotkey.ss58_address if hasattr(wallet, "hotkey") else wallet.ss58_address

        if isinstance(intent, bt.intents.SetWeights):
            uid = await self.query(ST.Uids, [intent.netuid, hk])
            assert uid is not None
            uids, vals = normalize_u16(intent.uids, intent.weights)
            self._weights[(intent.netuid, uid)] = list(zip(uids, vals, strict=True))
        elif isinstance(intent, bt.intents.CommitWeights):
            epoch = self._block // 360
            self._timelocked_commits.setdefault(intent.netuid, {}).setdefault(
                epoch, []
            ).append((hk, self._block, "0xdeadbeef", 999999))
        elif isinstance(intent, bt.intents.ServeAxon):
            for i, n in enumerate(self._neurons):
                if n.hotkey == hk:
                    self._neurons[i] = bt.MetagraphNeuron(
                        **{**n.__dict__, "axon": f"{intent.ip}:{intent.port}"}
                    )
        else:
            raise AssertionError(f"Unexpected intent type: {type(intent)}")

        return bt.ExtrinsicResult(
            success=True,
            message="ok",
            block_hash=bh,
            extrinsic_id=f"{self._block}-1",
        )

    async def submit_call(
        self, call: Any, wallet: Any, **kwargs: Any
    ) -> bt.ExtrinsicResult:
        signer = kwargs.get("signer")
        self.submitted_calls.append((call, signer))
        self._block += 1
        bh = await self._get_block_hash(self._block)
        hk = wallet.hotkey.ss58_address if hasattr(wallet, "hotkey") else wallet.ss58_address

        # Support bittensor.calls.Call(module, function, params)
        module = getattr(call, "module", None) or getattr(call, "pallet", None)
        func = getattr(call, "function", None) or getattr(call, "name", None)
        params = getattr(call, "params", None) or getattr(call, "args", None) or {}
        if (module, func) == ("Commitments", "set_commitment"):
            netuid = int(params["netuid"])
            fields = list((params["info"] or {}).get("fields") or [])
            # Normalize raw bytes to 0x-hex strings just like Subtensor storage readback.
            stored_fields = []
            for entry in fields:
                if isinstance(entry, dict):
                    stored_fields.append(
                        {
                            k: ("0x" + v.hex() if isinstance(v, (bytes, bytearray)) else v)
                            for k, v in entry.items()
                        }
                    )
            self._commitments[(netuid, hk)] = dict(
                block=self._block, deposit=0, info=dict(fields=stored_fields)
            )
        return bt.ExtrinsicResult(
            success=True,
            message="ok",
            block_hash=bh,
            extrinsic_id=f"{self._block}-2",
        )


# ---------------------------------------------------------------------------
# 1. Hard Mainnet Guard tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_network",
    [
        "finney",
        "FINNEY",
        "mainnet",
        "MAINNET",
        "main",
        "archive",
        "devnet",
        "local",
        "prod",
        "",
        "   ",
        "wss://entrypoint-finney.opentensor.ai:443",
        "wss://lite.chain.opentensor.ai:443",
        "wss://lite.sub.latent.to:443",
        "wss://archive.chain.opentensor.ai:443",
        "wss://archive.sub.latent.to:443",
        "wss://finney.opentensor.ai:443",
        "ws://test.finney.opentensor.ai:443",
        "https://test.finney.opentensor.ai:443",
        "wss://user:pass@test.finney.opentensor.ai:443",
        "wss://untrusted.example.com:443",
    ],
)
def test_hard_mainnet_guard_rejects_non_testnet_endpoints(bad_network):
    with pytest.raises(testnet.MainnetGuardError):
        testnet.resolve_testnet_endpoint(bad_network)


def test_hard_mainnet_guard_allows_testnet_and_optional_loopback():
    assert testnet.resolve_testnet_endpoint("test") == (
        "test",
        "wss://test.finney.opentensor.ai:443",
    )
    assert testnet.resolve_testnet_endpoint("wss://test.finney.opentensor.ai:443") == (
        "test",
        "wss://test.finney.opentensor.ai:443",
    )
    assert testnet.resolve_testnet_endpoint("ws://127.0.0.1:19944") == (
        "loopback",
        "ws://127.0.0.1:19944",
    )
    with pytest.raises(testnet.MainnetGuardError):
        testnet.resolve_testnet_endpoint("ws://127.0.0.1:19944", allow_loopback=False)


def test_post_connect_genesis_guard_rejects_finney_genesis():
    finney_client = FakeTestnetClient(genesis_hash=bt.settings.FINNEY_GENESIS_HASH)
    with pytest.raises(testnet.MainnetGuardError, match="Finney mainnet"):
        asyncio.run(testnet.assert_not_mainnet(finney_client))


def test_cli_refuses_finney_immediately():
    res = subprocess.run(
        [
            sys.executable,
            "-m",
            "subnet.node",
            "validator",
            "--task",
            tasks.RETRIEVAL,
            "--network",
            "finney",
            "--netuid",
            "1",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert res.returncode != 0
    assert "finney" in res.stderr.lower() or "forbidden" in res.stderr.lower()


# ---------------------------------------------------------------------------
# 2. Signed Endpoint Announcement Encoding / Decoding / Discovery
# ---------------------------------------------------------------------------


def test_endpoint_announcement_roundtrip_and_tamper_rejection(tmp_path):
    w = _make_wallet(tmp_path, "miner1", "hk1")
    payload = testnet.encode_endpoint_announcement(
        w,
        netuid=42,
        role="challenger",
        slot="1",
        task=tasks.RETRIEVAL,
        url="http://203.0.113.10:8101",
        name="challenger-1",
    )
    assert len(payload.encode("utf-8")) <= testnet.MAX_COMMITMENT_BYTES

    # Verify compatibility with real Bittensor v11 commitment_info encoder.
    info, reveal_round = commitment_info(payload)
    assert reveal_round is None
    assert len(info["fields"]) == 1

    # Simulate chain storage returning hex-encoded Raw/BigRaw fields.
    stored_fields = [
        {k: "0x" + v.hex() for k, v in entry.items()} for entry in info["fields"]
    ]
    nc = bt.NeuronCommitment(
        hotkey=w.hotkey.ss58_address,
        netuid=42,
        uid=11,
        block=500,
        queried_block=505,
        deposit=bt.Balance.from_rao(0),
        data="",
        encrypted=False,
        reveal_round=None,
        revealed=[],
        fields=stored_fields,
    )
    decoded = testnet.decode_and_verify_endpoint_announcement(
        nc,
        expected_netuid=42,
        expected_hotkey=w.hotkey.ss58_address,
        expected_uid=11,
        expected_task=tasks.RETRIEVAL,
    )
    assert decoded["slot"] == "1"
    assert decoded["role"] == "challenge"
    assert decoded["url"] == "http://203.0.113.10:8101"
    assert decoded["uid"] == 11
    assert decoded["hotkey"] == w.hotkey.ss58_address

    # Cross-subnet replay must fail.
    with pytest.raises(ValueError, match="netuid"):
        testnet.decode_and_verify_endpoint_announcement(
            payload, expected_netuid=99, expected_hotkey=w.hotkey.ss58_address
        )
    # Wrong hotkey (impersonation) must fail.
    other = transport.fresh_key()
    with pytest.raises(ValueError, match="hotkey"):
        testnet.decode_and_verify_endpoint_announcement(
            payload, expected_netuid=42, expected_hotkey=other.ss58_address
        )
    # Tampered URL must fail SR25519 verification.
    tampered = json.loads(payload)
    tampered["u"] = "http://198.51.100.77:8101"
    with pytest.raises(ValueError, match="SR25519"):
        testnet.decode_and_verify_endpoint_announcement(
            canonical(tampered).decode(),
            expected_netuid=42,
            expected_hotkey=w.hotkey.ss58_address,
        )
    # Mismatched slot & role rejected at encode time.
    with pytest.raises(ValueError, match="Slot"):
        testnet.encode_endpoint_announcement(
            w,
            netuid=42,
            role="challenger",
            slot="3",
            task=tasks.RETRIEVAL,
            url="http://203.0.113.10:8101",
            name="bad-slot",
        )
    # Path/query smuggling rejected at encode time.
    with pytest.raises(ValueError, match="path"):
        testnet.encode_endpoint_announcement(
            w,
            netuid=42,
            role="challenger",
            slot="1",
            task=tasks.RETRIEVAL,
            url="http://203.0.113.10:8101/evil?x=1",
            name="bad-url",
        )


def test_announce_and_discover_testnet_peers(tmp_path):
    client = FakeTestnetClient(netuid=42)
    val_w = _make_wallet(tmp_path, "val", "vhk")
    client.add_neuron(
        uid=5,
        hotkey=val_w.hotkey.ss58_address,
        coldkey=val_w.coldkeypub.ss58_address,
        stake_tao=120.0,
        validator_permit=True,
    )

    roles_and_uids = [
        ("m1", "challenger", "1", 10, 8101),
        ("m2", "challenger", None, 20, 8102),  # unslotted -> auto-assigned slot "2"
        ("m3", "auditor", "3", 30, 8103),
        ("m4", "auditor", None, 40, 8104),  # unslotted -> auto-assigned slot "4"
    ]
    miner_wallets = {}
    for wname, role, slot, uid, port in roles_and_uids:
        mw = _make_wallet(tmp_path, wname, "hk")
        miner_wallets[uid] = mw
        client.add_neuron(
            uid=uid,
            hotkey=mw.hotkey.ss58_address,
            coldkey=mw.coldkeypub.ss58_address,
            stake_tao=1.0,
        )
        res = asyncio.run(
            testnet.announce_miner_endpoint(
                client,
                mw,
                netuid=42,
                role=role,
                slot=slot,
                task=tasks.RETRIEVAL,
                external_ip="203.0.113.10",
                port=port,
                name=wname,
                serve_axon=True,
            )
        )
        assert res["uid"] == uid
        assert res["axon_tx"] is not None

    # Add a forged commitment on UID 99 (signed by wrong key) -> must be skipped.
    rogue_w = _make_wallet(tmp_path, "rogue", "hk")
    forged_payload = testnet.encode_endpoint_announcement(
        miner_wallets[10],
        netuid=42,
        role="challenger",
        slot="1",
        task=tasks.RETRIEVAL,
        url="http://198.51.100.9:9999",
        name="spoof",
    )
    forged_info, _ = commitment_info(forged_payload)
    client.add_neuron(
        uid=99,
        hotkey=rogue_w.hotkey.ss58_address,
        coldkey=rogue_w.coldkeypub.ss58_address,
        commitment_fields=[
            {k: "0x" + v.hex() for k, v in e.items()} for e in forged_info["fields"]
        ],
    )

    disc = asyncio.run(
        testnet.discover_testnet_peers(
            client, 42, task=tasks.RETRIEVAL, exclude_hotkeys={val_w.hotkey.ss58_address}
        )
    )
    assert disc["complete"] is True
    assert {s: p["uid"] for s, p in disc["peers"].items()} == {
        "1": 10,
        "2": 20,
        "3": 30,
        "4": 40,
    }
    assert all(p["axon_matches"] is True for p in disc["peers"].values())
    assert len(disc["skipped"]) == 1
    assert disc["skipped"][0]["uid"] == 99


# ---------------------------------------------------------------------------
# 3. Preflight, UID Remapping, Weight Publishing (Direct & CRv2) & Verification
# ---------------------------------------------------------------------------


def test_preflight_diagnostics_and_hotkey_only_wallet(tmp_path):
    client = FakeTestnetClient(netuid=42, commit_reveal=True)
    val_w = _make_wallet(tmp_path, "owner", "validator")
    client.set_balance(val_w.coldkeypub.ss58_address, 25.5)
    client.add_neuron(
        uid=7,
        hotkey=val_w.hotkey.ss58_address,
        coldkey=val_w.coldkeypub.ss58_address,
        stake_tao=100.0,
        validator_permit=True,
    )

    ok_report = asyncio.run(
        testnet.preflight(
            network="test",
            netuid=42,
            wallet_name="owner",
            wallet_hotkey="validator",
            wallet_path=tmp_path,
            min_balance_tao=10.0,
            require_validator_permit=True,
            client=client,
        )
    )
    assert ok_report["ok"] is True
    assert ok_report["real_tokens"] is False
    assert ok_report["commit_reveal_enabled"] is True
    assert ok_report["neuron"]["uid"] == 7
    assert ok_report["neuron"]["validator_permit"] is True
    assert ok_report["wallet"]["balance_tao"] == pytest.approx(25.5)

    # Low balance fails cleanly.
    low_bal = asyncio.run(
        testnet.preflight(
            network="test",
            netuid=42,
            wallet_name="owner",
            wallet_hotkey="validator",
            wallet_path=tmp_path,
            min_balance_tao=50.0,
            client=client,
        )
    )
    assert low_bal["ok"] is False
    assert any("balance" in e.lower() for e in low_bal["errors"])

    # Missing validator permit fails when required.
    client.add_neuron(
        uid=7,
        hotkey=val_w.hotkey.ss58_address,
        coldkey=val_w.coldkeypub.ss58_address,
        stake_tao=100.0,
        validator_permit=False,
    )
    no_permit = asyncio.run(
        testnet.preflight(
            network="test",
            netuid=42,
            wallet_name="owner",
            wallet_hotkey="validator",
            wallet_path=tmp_path,
            require_validator_permit=True,
            client=client,
        )
    )
    assert no_permit["ok"] is False
    assert any("permit" in e.lower() for e in no_permit["errors"])

    # Missing wallet hotkey file fails cleanly.
    missing_hk = asyncio.run(
        testnet.preflight(
            network="test",
            netuid=42,
            wallet_name="owner",
            wallet_hotkey="nonexistent-hk",
            wallet_path=tmp_path,
            client=client,
        )
    )
    assert missing_hk["ok"] is False
    assert any("hotkey" in e.lower() for e in missing_hk["errors"])


def test_uid_remapping_and_uid0_burn_fallback():
    hks = {s: transport.fresh_key().ss58_address for s in ("1", "2", "3", "4")}
    val_hk = transport.fresh_key().ss58_address
    live_map = {
        val_hk: 17,
        hks["1"]: 42,
        hks["2"]: 9,
        hks["3"]: 105,
        hks["4"]: 7,
    }
    v_uid, uid_by_actor = testnet.remap_actor_uids(
        hks, live_map, validator_hotkey=val_hk, validator_uid=17
    )
    assert v_uid == 17
    assert uid_by_actor == {"1": 42, "2": 9, "3": 105, "4": 7}

    uid_w, u16, burned = testnet.build_weight_vector(
        {"1": 0.35, "2": 0.35, "3": 0.15, "4": 0.15}, uid_by_actor
    )
    assert burned is False
    assert uid_w == {42: 0.35, 9: 0.35, 105: 0.15, 7: 0.15}
    assert u16 == {"7": 28086, "9": 65535, "42": 65535, "105": 28086}

    # Affine-style UID-0 burn fallback when zero miner weights exist.
    with pytest.raises(ValueError, match="burn_uid0_on_zero"):
        testnet.build_weight_vector({}, uid_by_actor, burn_uid0_on_zero=False)
    burn_w, burn_u16, burned_flag = testnet.build_weight_vector(
        {}, uid_by_actor, burn_uid0_on_zero=True
    )
    assert burned_flag is True
    assert burn_w == {0: 1.0}
    assert burn_u16 == {"0": 65535}

    # Validator UID collision rejected.
    with pytest.raises(ValueError, match="collides"):
        testnet.remap_actor_uids(
            hks, live_map, validator_hotkey=val_hk, validator_uid=42
        )


def _run_inprocess_tcp_round(tmp_path: Path, task_name: str = tasks.RETRIEVAL):
    """Spin up 4 real TCP HTTP miner servers in threads and run a signed validator round."""
    val_w = _make_wallet(tmp_path, "validator", "vhk")
    servers = []
    peers = {}
    miner_wallets = {}
    configs = [
        ("1", "challenger", "c1"),
        ("2", "challenger", "c2"),
        ("3", "auditor", "a1"),
        ("4", "auditor", "a2"),
    ]
    try:
        for slot, role, name in configs:
            mw = _make_wallet(tmp_path, f"miner_{slot}", f"hk_{slot}")
            miner_wallets[slot] = mw
            p = node.NodeParticipant(
                key=mw.hotkey, role=role, task=task_name, name=name, slot=slot
            )
            srv = node.build_miner_server("127.0.0.1", 0, p)
            import threading

            t = threading.Thread(
                target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
            )
            t.start()
            servers.append((srv, t))
            peers[slot] = dict(
                slot=slot,
                role=p.contract_role,
                hotkey=mw.hotkey.ss58_address,
                url=f"http://127.0.0.1:{srv.server_port}",
                name=name,
            )
        doc = node.run_remote_market(val_w.hotkey, peers, task_name, seed=0)
        return val_w, miner_wallets, doc
    finally:
        for srv, t in servers:
            srv.shutdown()
            srv.server_close()
            t.join(timeout=2.0)


@pytest.mark.parametrize("commit_reveal", [False, True])
def test_publish_and_verify_testnet_result_direct_and_commit_reveal(
    tmp_path, commit_reveal
):
    val_w, miner_wallets, doc = _run_inprocess_tcp_round(tmp_path, tasks.RETRIEVAL)
    bundle = dict(format=proof.FORMAT, market=doc, chain=None)
    proof.verify_bundle(bundle)

    client = FakeTestnetClient(netuid=42, commit_reveal=commit_reveal)
    client.add_neuron(
        uid=17,
        hotkey=val_w.hotkey.ss58_address,
        coldkey=val_w.coldkeypub.ss58_address,
        stake_tao=200.0,
        validator_permit=True,
    )
    live_slot_uids = {"1": 42, "2": 9, "3": 105, "4": 7}
    for slot, uid in live_slot_uids.items():
        mw = miner_wallets[slot]
        client.add_neuron(
            uid=uid,
            hotkey=mw.hotkey.ss58_address,
            coldkey=mw.coldkeypub.ss58_address,
            stake_tao=1.0,
        )

    testnet_doc = asyncio.run(
        testnet.publish_testnet_result(
            client,
            val_w,
            bundle,
            netuid=42,
            network="test",
        )
    )
    tp = testnet_doc["testnet"]
    assert testnet_doc["format"] == testnet.TESTNET_FORMAT
    assert tp["real_tokens"] is False
    assert tp["validator_uid"] == 17
    assert tp["uid_by_actor"] == live_slot_uids
    assert tp["commitment_blake2b"] == proof.anchor(doc)
    assert tp["weights_mode"] == ("commit_reveal" if commit_reveal else "direct")
    assert len(client.executed_intents) == 1
    if commit_reveal:
        assert isinstance(client.executed_intents[0], bt.intents.CommitWeights)
    else:
        assert isinstance(client.executed_intents[0], bt.intents.SetWeights)
    assert len(client.submitted_calls) == 1
    assert client.submitted_calls[0][1] == "hotkey"

    # Read-only verification succeeds.
    ver = asyncio.run(
        testnet.verify_testnet_receipt(testnet_doc, network="test", client=client)
    )
    assert ver["ok"] is True
    assert ver["commitment_verified"] is True
    assert ver["validator_uid"] == 17
    assert ver["uid_by_actor"] == live_slot_uids
    assert ver["real_tokens"] is False
    if commit_reveal:
        assert ver["weights_status"] == "commit_reveal_pending"
        # Simulate chain auto-reveal populating ST.Weights -> now verified_revealed.
        client._weights[(42, 17)] = [(int(u), v) for u, v in tp["weights_u16"].items()]
        ver_revealed = asyncio.run(
            testnet.verify_testnet_receipt(testnet_doc, network="test", client=client)
        )
        assert ver_revealed["weights_status"] == "verified_revealed"
    else:
        assert ver["weights_status"] == "verified_direct"
        # Also verify passing a plain benchmark-bounty/2 bundle + explicit netuid.
        ver_bundle = asyncio.run(
            testnet.verify_testnet_receipt(
                bundle, network="test", netuid=42, client=client
            )
        )
        assert ver_bundle["ok"] is True
        assert ver_bundle["weights_status"] == "verified_direct"

    # Tampering with on-chain commitment must fail verification.
    orig_fields = deepcopy(
        client._commitments[(42, val_w.hotkey.ss58_address)]["info"]["fields"]
    )
    client._commitments[(42, val_w.hotkey.ss58_address)]["info"]["fields"] = [
        {"BlakeTwo256": "0x" + "00" * 32}
    ]
    with pytest.raises(ValueError, match="commitment mismatch"):
        asyncio.run(
            testnet.verify_testnet_receipt(testnet_doc, network="test", client=client)
        )
    client._commitments[(42, val_w.hotkey.ss58_address)]["info"]["fields"] = orig_fields

    # Weight mismatch / missing pending CRv2 commit must fail verification.
    if commit_reveal:
        client._weights.pop((42, 17), None)
        client._timelocked_commits.pop(42, None)
        with pytest.raises(ValueError, match="Commit-reveal is active"):
            asyncio.run(
                testnet.verify_testnet_receipt(testnet_doc, network="test", client=client)
            )
    else:
        client._weights[(42, 17)] = [(42, 65535)]
        with pytest.raises(ValueError, match="Weight recipients differ"):
            asyncio.run(
                testnet.verify_testnet_receipt(testnet_doc, network="test", client=client)
            )

    # Tampering with signed testnet attestation must fail before chain reads.
    tampered_doc = deepcopy(testnet_doc)
    tampered_doc["testnet"]["validator_uid"] = 999
    with pytest.raises(ValueError, match="attestation"):
        asyncio.run(
            testnet.verify_testnet_receipt(tampered_doc, network="test", client=client)
        )


def test_peers_file_formats_and_node_security_invariants(tmp_path):
    keys = [transport.fresh_key() for _ in range(4)]
    list_file = tmp_path / "peers_list.json"
    list_file.write_text(
        json.dumps(
            [
                {"role": "challenger", "host": "127.0.0.1", "port": 8101, "hotkey": keys[0].ss58_address},
                {"role": "challenger", "url": "http://127.0.0.1:8102", "hotkey": keys[1].ss58_address},
                {"role": "auditor", "url": "http://127.0.0.1:8103", "hotkey": keys[2].ss58_address},
                {"role": "auditor", "host": "127.0.0.1", "port": 8104, "hotkey": keys[3].ss58_address},
            ]
        ),
        encoding="utf-8",
    )
    loaded = node.load_peers_file(list_file)
    assert set(loaded) == {"1", "2", "3", "4"}
    assert loaded["1"]["url"] == "http://127.0.0.1:8101"
    assert loaded["3"]["role"] == "audit"

    # Duplicate hotkey rejected.
    dup_file = tmp_path / "dup.json"
    dup_file.write_text(
        json.dumps(
            {
                "1": {"url": "http://127.0.0.1:8101", "hotkey": keys[0].ss58_address},
                "2": {"url": "http://127.0.0.1:8102", "hotkey": keys[0].ss58_address},
                "3": {"url": "http://127.0.0.1:8103", "hotkey": keys[2].ss58_address},
                "4": {"url": "http://127.0.0.1:8104", "hotkey": keys[3].ss58_address},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Four distinct"):
        node.load_peers_file(dup_file)

    # NodeParticipant security checks: replay, wrong task, cross-validator hijack.
    miner_key = keys[0]
    val_key = transport.fresh_key()
    other_val = transport.fresh_key()
    participant = node.NodeParticipant(
        key=miner_key, role="challenger", task=tasks.RETRIEVAL, name="c1", slot="1"
    )
    registry = {str(i + 1): keys[i].ss58_address for i in range(4)}
    draws = {"v1": digest("a" * 64), "v2": digest("b" * 64)}
    spec = tasks.contract(tasks.RETRIEVAL, "0" * 32, registry, 0, draws)

    commit_pkt = transport.envelope(
        val_key,
        miner_key.ss58_address,
        transport.BASE + "commit",
        dict(contract=spec, uid="1", version="v1", seal=None),
    )
    commit_reply = participant.reply("commit", commit_pkt)
    seal = {"1": commit_reply["body"]["result"]["commitment"]}

    # Replaying exact same packet must raise AuthError.
    with pytest.raises(bt.http_auth.AuthError):
        participant.reply("commit", commit_pkt)

    # Different validator attempting to reveal the first validator's scope must fail.
    hijack_pkt = transport.envelope(
        other_val,
        miner_key.ss58_address,
        transport.BASE + "reveal",
        dict(contract=spec, uid="1", version="v1", seal=seal),
    )
    with pytest.raises(ValueError, match="Validator mismatch"):
        participant.reply("reveal", hijack_pkt)

    # Wrong task rejected.
    wrong_spec = tasks.contract(tasks.MATH, "1" * 32, registry, 0, draws)
    wrong_task_pkt = transport.envelope(
        val_key,
        miner_key.ss58_address,
        transport.BASE + "commit",
        dict(contract=wrong_spec, uid="1", version="v1", seal=None),
    )
    with pytest.raises(ValueError, match="Miner configured for"):
        participant.reply("commit", wrong_task_pkt)


def test_vsr_math500_standalone_tcp_round(tmp_path):
    _, _, doc = _run_inprocess_tcp_round(tmp_path, tasks.MATH)
    bundle = dict(format=proof.FORMAT, market=doc, chain=None)
    res = proof.verify_bundle(bundle)
    assert res["paid"] == {"1": 7000, "3": 1500, "4": 1500}
    assert res["proposed_weights"] == {"1": 0.7, "3": 0.15, "4": 0.15}
    assert res["versions"]["v1"]["changes"] == 84
    assert res["versions"]["v2"]["changes"] == 0


@pytest.mark.parametrize("commit_reveal", [False, True])
def test_publish_uid0_burn_on_frozen_round(tmp_path, commit_reveal):
    val_w = _make_wallet(tmp_path, "val", "vhk")
    client = FakeTestnetClient(netuid=42, commit_reveal=commit_reveal)
    client.add_neuron(
        uid=17,
        hotkey=val_w.hotkey.ss58_address,
        coldkey=val_w.coldkeypub.ss58_address,
        stake_tao=100.0,
        validator_permit=True,
    )
    res = asyncio.run(
        testnet.publish_uid0_burn(
            client,
            val_w,
            netuid=42,
            reason="Frozen round: missing reviewer",
            network="test",
        )
    )
    assert res["burned_to_uid0"] is True
    assert res["weights_u16"] == {"0": 65535}
    assert res["real_tokens"] is False
    assert res["weights_mode"] == ("commit_reveal" if commit_reveal else "direct")
    assert len(client.executed_intents) == 1
    if commit_reveal:
        assert isinstance(client.executed_intents[0], bt.intents.CommitWeights)
    else:
        assert isinstance(client.executed_intents[0], bt.intents.SetWeights)
        assert client._weights[(42, 17)] == [(0, 65535)]


def test_validator_metrics_server_healthz_and_prometheus():
    import threading

    val_key = transport.fresh_key()
    metrics = node.NodeMetrics(service="validator", base_labels={"task": tasks.RETRIEVAL})
    metrics.inc("bb_validator_rounds_total", task=tasks.RETRIEVAL, status="ok")
    metrics.inc("bb_validator_weight_sets_total", mode="direct", status="ok")
    metrics.set_gauge("bb_validator_last_weight_set_ok", 1.0)
    srv = node.build_validator_metrics_server(
        "127.0.0.1", 0, hotkey=val_key.ss58_address, task=tasks.RETRIEVAL, metrics=metrics
    )
    t = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    t.start()
    try:
        base_url = f"http://127.0.0.1:{srv.server_port}"
        st, _, raw = _http_get(base_url, "/healthz")
        assert st == 200
        payload = json.loads(raw)
        assert payload["service"] == "benchmark-bounty-validator"
        assert payload["hotkey"] == val_key.ss58_address
        assert payload["rounds_total"] == 1

        st_m, ct_m, raw_m = _http_get(base_url, "/metrics")
        assert st_m == 200
        assert "text/plain" in ct_m
        txt = raw_m.decode("utf-8")
        assert "bb_validator_rounds_total" in txt
        assert "bb_validator_weight_sets_total" in txt
        assert "bb_validator_last_weight_set_ok" in txt
    finally:
        srv.shutdown()
        srv.server_close()
        t.join(timeout=2.0)


# ---------------------------------------------------------------------------
# 4. Real Multi-Process Standalone TCP Miners + Validator CLI End-to-End
# ---------------------------------------------------------------------------


def test_multiprocess_standalone_tcp_miners_and_validator_cli(tmp_path):
    """Spawn 4 independent `subnet.node miner` OS processes on ephemeral TCP ports,
    inspect `/healthz` and `/metrics`, test auth rejection, run `subnet.node validator`
    CLI (single-shot AND `--loop`), verify receipts with `subnet.proof` + `python -m subnet --verify`,
    and verify graceful SIGTERM shutdown.
    """
    specs = [
        ("1", "challenger", "challenger-1"),
        ("2", "challenger", "challenger-2"),
        ("3", "auditor", "auditor-1"),
        ("4", "auditor", "auditor-2"),
    ]
    procs: list[subprocess.Popen] = []
    peers: dict[str, dict] = {}
    miner_infos: dict[str, dict] = {}

    try:
        for slot, role, name in specs:
            ready_file = tmp_path / f"ready-{slot}.json"
            cmd = [
                sys.executable,
                "-m",
                "subnet.node",
                "miner",
                "--role",
                role,
                "--slot",
                slot,
                "--name",
                name,
                "--task",
                tasks.RETRIEVAL,
                "--host",
                "127.0.0.1",
                "--port",
                "0",
                "--ready-file",
                str(ready_file),
            ]
            # Mix persistent wallet keys (slots 1,3) and ephemeral keys (slots 2,4).
            if slot in ("1", "3"):
                _make_wallet(tmp_path / "wallets", f"miner{slot}", f"hk{slot}")
                cmd.extend(
                    [
                        "--wallet-name",
                        f"miner{slot}",
                        "--wallet-hotkey",
                        f"hk{slot}",
                        "--wallet-path",
                        str(tmp_path / "wallets"),
                    ]
                )
            else:
                cmd.append("--ephemeral-key")

            proc = subprocess.Popen(
                cmd,
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            procs.append(proc)
            info = _wait_ready(ready_file, proc)
            miner_infos[slot] = info
            peers[slot] = dict(
                slot=slot,
                role=role,
                name=name,
                hotkey=info["hotkey"],
                url=info["url"],
            )

        # Verify 4 distinct OS processes, 4 distinct TCP ports, 4 distinct hotkeys.
        assert len({p["url"] for p in peers.values()}) == 4
        assert len({p["hotkey"] for p in peers.values()}) == 4
        assert len({info["pid"] for info in miner_infos.values()} | {os.getpid()}) == 5

        # Inspect /healthz and /metrics over real TCP on every miner.
        for slot, info in miner_infos.items():
            st, ct, raw = _http_get(info["url"], "/healthz")
            assert st == 200
            assert "application/json" in ct
            h = json.loads(raw)
            assert h["status"] == "ok"
            assert h["hotkey"] == info["hotkey"]
            assert h["task"] == tasks.RETRIEVAL
            assert h["protocol_version"] == testnet.ENDPOINT_PROTOCOL

            st_m, ct_m, raw_m = _http_get(info["url"], "/metrics")
            assert st_m == 200
            assert "text/plain" in ct_m
            metrics_text = raw_m.decode("utf-8")
            assert "bb_node_up" in metrics_text
            assert "bb_http_requests_total" in metrics_text

        # Send a forged/invalid Bittensor-signed POST to miner 1 -> must reject 401 & count auth failure.
        bad_key = transport.fresh_key()
        bad_pkt = transport.envelope(
            bad_key,
            peers["1"]["hotkey"],
            transport.BASE + "commit",
            {"forged": True},
        )
        # Corrupt the signature so bt.http_auth.verify raises AuthError.
        bad_pkt["headers"]["X-Bittensor-Signature"] = "0x" + "00" * 64
        parts = urlsplit(peers["1"]["url"])
        conn = http.client.HTTPConnection(parts.hostname, parts.port, timeout=5)
        try:
            conn.request(
                "POST",
                transport.BASE + "commit",
                body=canonical(bad_pkt["body"]),
                headers={**bad_pkt["headers"], "Content-Type": "application/json"},
            )
            bad_resp = conn.getresponse()
            bad_resp.read()
            assert bad_resp.status == 401
        finally:
            conn.close()

        _, _, m1_raw = _http_get(peers["1"]["url"], "/metrics")
        assert "bb_auth_failures_total" in m1_raw.decode("utf-8")

        # Write peers.json and run standalone `subnet.node validator` CLI.
        peers_file = tmp_path / "peers.json"
        peers_file.write_text(json.dumps(peers, indent=2), encoding="utf-8")
        receipt_file = tmp_path / "receipt.json"

        val_res = subprocess.run(
            [
                sys.executable,
                "-m",
                "subnet.node",
                "validator",
                "--task",
                tasks.RETRIEVAL,
                "--peers",
                str(peers_file),
                "--budget",
                "100",
                "--out",
                str(receipt_file),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert val_res.returncode == 0, f"validator stderr: {val_res.stderr}"
        val_summary = json.loads(val_res.stdout)
        assert val_summary["verified_exchanges"] == 8
        assert val_summary["certificate_status"] == "issued_at_snapshot"
        assert val_summary["changes"] == [4, 0]

        # Verify receipt with `subnet.proof.verify_bundle` AND `subnet.market.verify_market`.
        bundle = json.loads(receipt_file.read_bytes())
        assert bundle["format"] == proof.FORMAT
        assert bundle["chain"] is None
        verified = proof.verify_bundle(bundle)
        assert verified["paid"] == {"1": 3500, "2": 3500, "3": 1500, "4": 1500}
        assert verified["winners"] == {tasks.DUP: ["1"], tasks.DEPTH: ["2"]}
        assert market.verify_market(bundle["market"])["certificate"]["id"] == val_summary["certificate"]

        # Verify interoperability with existing `python -m subnet --verify`.
        cli_ver = subprocess.run(
            [sys.executable, "-m", "subnet", "--verify", str(receipt_file)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert cli_ver.returncode == 0, f"subnet --verify stderr: {cli_ver.stderr}"

        # Confirm miners recorded completed rounds on /metrics.
        for slot in ("1", "2", "3", "4"):
            _, _, raw_m = _http_get(peers[slot]["url"], "/metrics")
            assert "bb_rounds_completed_total" in raw_m.decode("utf-8")

        # Exercise validator continuous epoch loop (`--loop --interval 0.05 --max-rounds 2`).
        loop_dir = tmp_path / "loop_receipts"
        loop_dir.mkdir()
        loop_res = subprocess.run(
            [
                sys.executable,
                "-m",
                "subnet.node",
                "validator",
                "--task",
                tasks.RETRIEVAL,
                "--peers",
                str(peers_file),
                "--loop",
                "--interval",
                "0.05",
                "--max-rounds",
                "2",
                "--out",
                str(loop_dir),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert loop_res.returncode == 0, f"loop stderr: {loop_res.stderr}"
        loop_lines = [json.loads(line) for line in loop_res.stdout.strip().splitlines()]
        assert len(loop_lines) == 2
        assert loop_lines[0]["order"] != loop_lines[1]["order"]
        for idx in (1, 2):
            rb = json.loads((loop_dir / f"round-{idx:04d}.json").read_bytes())
            proof.verify_bundle(rb)

        # Verify graceful SIGTERM shutdown exits 0 on all 4 standalone miners.
        for proc in procs:
            proc.send_signal(signal.SIGTERM)
        for proc in procs:
            code = proc.wait(timeout=5)
            assert code == 0, f"Expected graceful exit 0 on SIGTERM, got {code}"
        procs.clear()
    finally:
        for proc in procs:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)
