"""Opt-in Bittensor Testnet integration, preflight, peer discovery, and verification.

Targets Bittensor Testnet (`test.finney.opentensor.ai`) only (plus explicit
loopback URLs for automated tests). Every entry point enforces a hard mainnet
guard at both URL resolution and post-connect genesis verification, and keeps
`fallback_endpoints=[]` / `archive_endpoints=[]` so the SDK can never silently
rotate onto Finney mainnet.

Built against the installed `bittensor 11.3.11` async `Client` API (`bt.Client`,
`bt.Wallet`, `bt.intents.SetWeights`, `bt.intents.CommitWeights`,
`bt.intents.ServeAxon`, `bt.calls.Commitments.set_commitment`,
`bt.storage.SubtensorModule`, `bt.storage.Commitments`).

Testnet tTAO carries zero real-world monetary value (`real_tokens=False`).
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import ipaddress
import json
import math
import sys
from contextlib import asynccontextmanager
from hashlib import blake2b
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import bittensor as bt
from bittensor.intents.commitments import commitment_info
from bittensor.intents.weights import normalize as normalize_u16_weights

from bounty.protocol import canonical, digest
from subnet.localchain import ST, verify_weights
from subnet.market import sign_statement, verify_statement
from subnet.proof import anchor, verify_payload
from subnet.tasks import TASKS, require

TESTNET_NETWORK = "test"
TESTNET_ENDPOINT = bt.settings.NETWORKS["test"]
TESTNET_FORMAT = "benchmark-bounty/testnet-v1"
ENDPOINT_PROTOCOL = "bb-node/1"
MAX_COMMITMENT_BYTES = 512

ALLOWED_TESTNET_HOSTS = frozenset(
    {
        "test.finney.opentensor.ai",
        "test.chain.opentensor.ai",
    }
)
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
FORBIDDEN_NETWORKS = frozenset(
    {
        "finney",
        "mainnet",
        "main",
        "archive",
        "devnet",
        "subtensor",
        "prod",
        "production",
        "local",
    }
)
FORBIDDEN_HOST_MARKERS = (
    "entrypoint-finney",
    "lite.chain.opentensor.ai",
    "lite.sub.latent.to",
    "archive.chain.opentensor.ai",
    "archive.sub.latent.to",
    "finney.opentensor.ai",
)

ROLE_ALIASES = {
    "challenger": "challenge",
    "challenge": "challenge",
    "auditor": "audit",
    "audit": "audit",
}
SLOT_TO_ROLE = {
    "1": "challenge",
    "2": "challenge",
    "3": "audit",
    "4": "audit",
}


class MainnetGuardError(ValueError):
    """Raised whenever a mainnet, archive, or non-testnet endpoint is requested."""


def _guard(condition: bool, message: str) -> None:
    if not condition:
        raise MainnetGuardError(message)


def normalize_role(role: str) -> str:
    if not isinstance(role, str):
        raise ValueError("Role must be a string")
    normalized = ROLE_ALIASES.get(role.strip().lower())
    if normalized is None:
        raise ValueError(f"Unsupported role {role!r}; expected challenger or auditor")
    return normalized


def resolve_testnet_endpoint(
    network: str = TESTNET_NETWORK, *, allow_loopback: bool = True
) -> tuple[str, str]:
    """Validate and resolve a Bittensor Testnet endpoint with a hard mainnet guard.

    Accepts:
    - `"test"` -> `("test", "wss://test.finney.opentensor.ai:443")`
    - Explicit `wss://` URL pointing to an allowlisted Bittensor Testnet host
    - Explicit `ws://` or `wss://` loopback URL (`127.0.0.1`, `localhost`, `::1`)
      when `allow_loopback=True` (intended for local tests)

    Rejects `"finney"`, `"mainnet"`, `"archive"`, `"devnet"`, any Finney/mainnet
    URL, and any unknown public endpoint.
    """
    _guard(
        isinstance(network, str) and bool(network.strip()),
        "Network must be 'test' or an explicit testnet ws(s):// URL",
    )
    raw = network.strip()
    lower = raw.lower()
    if lower == TESTNET_NETWORK:
        return TESTNET_NETWORK, TESTNET_ENDPOINT
    if lower in FORBIDDEN_NETWORKS:
        raise MainnetGuardError(
            f"Refusing forbidden network {raw!r}: only Bittensor Testnet ('test') "
            "or explicit loopback test endpoints are permitted"
        )
    if "://" not in raw:
        raise MainnetGuardError(
            f"Refusing unknown network {raw!r}: only 'test' or an explicit "
            "testnet wss:// URL is permitted"
        )

    parts = urlsplit(raw)
    _guard(
        parts.scheme in ("ws", "wss"),
        f"Refusing non-WebSocket endpoint {raw!r}; expected wss:// or ws://",
    )
    _guard(
        parts.username is None and parts.password is None,
        f"Refusing endpoint with embedded credentials: {raw!r}",
    )
    host = (parts.hostname or "").lower().rstrip(".")
    _guard(bool(host), f"Endpoint missing hostname: {raw!r}")

    # Allowlisted public Bittensor Testnet hosts (TLS required).
    if host in ALLOWED_TESTNET_HOSTS:
        _guard(
            parts.scheme == "wss",
            f"Public Testnet endpoint {raw!r} must use TLS (wss://)",
        )
        return TESTNET_NETWORK, raw

    # Explicit loopback hosts for automated tests.
    if host in LOOPBACK_HOSTS:
        _guard(
            allow_loopback,
            f"Loopback endpoint {raw!r} is disabled; use 'test' or a public Testnet URL",
        )
        return "loopback", raw

    # Explicit diagnostics for Finney / mainnet hosts.
    if any(marker in host for marker in FORBIDDEN_HOST_MARKERS) or "mainnet" in host:
        raise MainnetGuardError(
            f"HARD MAINNET GUARD: refusing Bittensor mainnet/archive endpoint {raw!r}"
        )

    raise MainnetGuardError(
        f"HARD MAINNET GUARD: refusing non-testnet endpoint {raw!r}; "
        f"allowed hosts: {sorted(ALLOWED_TESTNET_HOSTS)}"
    )


def _normalize_hex_hash(value: Any) -> str:
    if isinstance(value, (bytes, bytearray)):
        return "0x" + bytes(value).hex()
    if isinstance(value, str):
        v = value.strip().lower()
        if not v:
            return ""
        return v if v.startswith("0x") else "0x" + v
    return ""


async def _read_genesis_hash(client: Any) -> str:
    """Query block 0 hash using the Bittensor v11 client / substrate."""
    genesis = None
    substrate = getattr(client, "_substrate", None)
    if substrate is not None and hasattr(substrate, "block_hash"):
        try:
            genesis = await substrate.block_hash(0)
        except Exception:
            genesis = None
    if not genesis and hasattr(client, "query"):
        genesis = await client.query(bt.storage.System.BlockHash, [0])
    normalized = _normalize_hex_hash(genesis)
    _guard(
        len(normalized) == 66 and normalized.startswith("0x"),
        f"Unable to verify chain genesis hash (got {genesis!r})",
    )
    return normalized


async def _read_block_hash(client: Any, block_number: int) -> str:
    substrate = getattr(client, "_substrate", None)
    if substrate is not None and hasattr(substrate, "block_hash"):
        try:
            bh = await substrate.block_hash(int(block_number))
            normalized = _normalize_hex_hash(bh)
            if len(normalized) == 66:
                return normalized
        except Exception:
            pass
    bh = await client.query(bt.storage.System.BlockHash, [int(block_number)])
    normalized = _normalize_hex_hash(bh)
    require(
        len(normalized) == 66 and normalized.startswith("0x"),
        f"Block hash unavailable for block {block_number}",
    )
    return normalized


async def assert_not_mainnet(client: Any) -> str:
    """Verify the connected chain is NOT Bittensor Finney mainnet."""
    genesis = await _read_genesis_hash(client)
    finney = _normalize_hex_hash(bt.settings.FINNEY_GENESIS_HASH)
    if genesis == finney:
        raise MainnetGuardError(
            f"HARD MAINNET GUARD: connected chain genesis {genesis} matches "
            "Bittensor Finney mainnet; aborting immediately"
        )
    return genesis


@asynccontextmanager
async def open_testnet_client(
    network: str = TESTNET_NETWORK,
    *,
    allow_loopback: bool = True,
    substrate: Any = None,
):
    """Open a guarded Bittensor v11 `bt.Client` locked to Testnet (no fallbacks)."""
    label, endpoint = resolve_testnet_endpoint(network, allow_loopback=allow_loopback)
    client = bt.Client(
        endpoint,
        fallback_endpoints=[],
        archive_endpoints=[],
        substrate=substrate,
    )
    await client.__aenter__()
    try:
        genesis = await assert_not_mainnet(client)
        yield client, label, endpoint, genesis
    finally:
        await client.close()


def build_wallet(
    wallet_name: str,
    wallet_hotkey: str,
    wallet_path: str | Path | None = None,
) -> bt.Wallet:
    """Construct a Bittensor v11 `Wallet` without touching `~/.bittensor` when path is given."""
    require(
        isinstance(wallet_name, str) and bool(wallet_name.strip()),
        "wallet_name is required",
    )
    require(
        isinstance(wallet_hotkey, str) and bool(wallet_hotkey.strip()),
        "wallet_hotkey is required",
    )
    if wallet_path is not None:
        return bt.Wallet(
            name=wallet_name, hotkey=wallet_hotkey, path=str(Path(wallet_path))
        )
    return bt.Wallet(name=wallet_name, hotkey=wallet_hotkey)


def inspect_wallet_files(
    wallet_name: str,
    wallet_hotkey: str,
    wallet_path: str | Path | None = None,
) -> dict[str, Any]:
    """Read-only inspection of coldkey/hotkey files without triggering password prompts."""
    w = build_wallet(wallet_name, wallet_hotkey, wallet_path)
    coldkey_exists = bool(w.coldkey_file.exists_on_device())
    coldkeypub_exists = bool(w.coldkeypub_file.exists_on_device())
    hotkey_exists = bool(w.hotkey_file.exists_on_device())
    coldkey_encrypted = (
        bool(w.coldkey_file.is_encrypted()) if coldkey_exists else None
    )
    hotkey_encrypted = bool(w.hotkey_file.is_encrypted()) if hotkey_exists else None

    coldkey_ss58 = None
    if coldkeypub_exists:
        try:
            coldkey_ss58 = w.coldkeypub.ss58_address
        except Exception:
            coldkey_ss58 = None

    hotkey_ss58 = None
    if hotkey_exists:
        try:
            if not hotkey_encrypted:
                hotkey_ss58 = w.hotkey.ss58_address
            elif w.hotkeypub_file.exists_on_device():
                hotkey_ss58 = w.hotkeypub.ss58_address
        except Exception:
            hotkey_ss58 = None
    elif w.hotkeypub_file.exists_on_device():
        try:
            hotkey_ss58 = w.hotkeypub.ss58_address
        except Exception:
            hotkey_ss58 = None

    return dict(
        name=wallet_name,
        hotkey_name=wallet_hotkey,
        coldkey_exists=coldkey_exists,
        coldkeypub_exists=coldkeypub_exists,
        hotkey_exists=hotkey_exists,
        coldkey_encrypted=coldkey_encrypted,
        hotkey_encrypted=hotkey_encrypted,
        coldkey_ss58=coldkey_ss58,
        hotkey_ss58=hotkey_ss58,
    )


def _validate_endpoint_url(url: str) -> tuple[str, str, int, str]:
    require(isinstance(url, str) and bool(url.strip()), "Endpoint URL is required")
    parts = urlsplit(url.strip())
    require(
        parts.scheme in ("http", "https"),
        f"Endpoint URL must use http:// or https:// (got {url!r})",
    )
    require(
        parts.username is None and parts.password is None,
        "Endpoint URL must not include credentials",
    )
    require(
        parts.path in ("", "/") and not parts.query and not parts.fragment,
        f"Endpoint URL must not include a path, query, or fragment (got {url!r})",
    )
    host = parts.hostname
    require(bool(host), f"Endpoint URL missing host: {url!r}")
    port = parts.port
    if port is None:
        port = 443 if parts.scheme == "https" else 80
    require(1 <= port <= 65535, f"Endpoint port out of range: {port}")
    formatted_host = f"[{host}]" if ":" in host else host
    normalized = f"{parts.scheme}://{formatted_host}:{port}"
    return parts.scheme, host, port, normalized


def _resolve_hotkey_signer(key_or_wallet: Any):
    """Resolve an SR25519 hotkey signer (`Keypair` or `Wallet`)."""
    if hasattr(key_or_wallet, "hotkey") and not hasattr(key_or_wallet, "sign"):
        return key_or_wallet.hotkey
    return bt.signing.resolve_signer(key_or_wallet, role="hotkey")


def encode_endpoint_announcement(
    key_or_wallet: Any,
    *,
    netuid: int,
    role: str,
    task: str,
    url: str,
    name: str,
    slot: str | None = None,
    version: int = 1,
) -> str:
    """Encode a compact, SR25519-signed on-chain endpoint commitment (<= 512 bytes)."""
    require(type(netuid) is int and netuid > 0, "netuid must be a positive integer")
    canonical_role = normalize_role(role)
    require(task in TASKS, f"Unsupported task {task!r}")
    require(
        isinstance(name, str) and 1 <= len(name.strip()) <= 32,
        "Miner name must be 1 to 32 characters",
    )
    require(type(version) is int and version == 1, "Unsupported announcement version")
    if slot is not None:
        slot = str(slot)
        require(
            slot in SLOT_TO_ROLE and SLOT_TO_ROLE[slot] == canonical_role,
            f"Slot {slot!r} does not match role {canonical_role!r}",
        )
    _, _, _, normalized_url = _validate_endpoint_url(url)
    signer = _resolve_hotkey_signer(key_or_wallet)
    hotkey_ss58 = signer.ss58_address

    unsigned: dict[str, Any] = {
        "hk": hotkey_ss58,
        "n": netuid,
        "name": name.strip(),
        "p": ENDPOINT_PROTOCOL,
        "r": canonical_role,
        "t": task,
        "u": normalized_url,
        "v": version,
    }
    if slot is not None:
        unsigned["s"] = slot

    sig_bytes = bytes(signer.sign(canonical(unsigned)))
    sig_b64 = base64.urlsafe_b64encode(sig_bytes).decode("ascii").rstrip("=")
    signed_doc = {**unsigned, "sig": sig_b64}
    encoded = canonical(signed_doc).decode("utf-8")
    require(
        len(encoded.encode("utf-8")) <= MAX_COMMITMENT_BYTES,
        f"Announcement exceeds {MAX_COMMITMENT_BYTES}-byte commitment limit",
    )
    return encoded


def decode_commitment_text(entry: Any) -> str | None:
    """Extract UTF-8 commitment text from a `NeuronCommitment`, raw record, or string."""
    if entry is None:
        return None
    if isinstance(entry, str):
        text = entry.strip()
        if text.lower().startswith("bigraw:0x"):
            return bytes.fromhex(text.split(":", 1)[1][2:]).decode("utf-8")
        return text or None

    # Raw CommitmentOf storage dict: {"block": ..., "info": {"fields": [...]}}
    if isinstance(entry, dict):
        fields = list(((entry.get("info") or {}).get("fields")) or [])
        return _decode_raw_fields(fields)

    # bittensor.NeuronCommitment / bittensor.Commitment dataclass
    fields = getattr(entry, "fields", None)
    if fields:
        decoded_fields = _decode_raw_fields(fields)
        if decoded_fields:
            return decoded_fields
    value = getattr(entry, "value", None)
    if isinstance(value, str) and value.strip():
        return decode_commitment_text(value)
    data = getattr(entry, "data", None)
    if isinstance(data, str) and data.strip():
        return decode_commitment_text(data)
    return None


def _flatten_fields(fields: list[Any]) -> list[Any]:
    out: list[Any] = []
    for item in fields:
        if isinstance(item, list):
            out.extend(_flatten_fields(item))
        else:
            out.append(item)
    return out


def _decode_raw_fields(fields: list[Any]) -> str | None:
    raw = bytearray()
    for item in _flatten_fields(fields):
        if not isinstance(item, dict):
            continue
        for variant, payload in item.items():
            if not (variant.startswith("Raw") or variant == "BigRaw"):
                continue
            if isinstance(payload, (bytes, bytearray)):
                raw.extend(payload)
            elif isinstance(payload, str):
                cleaned = payload.removeprefix("0x")
                try:
                    raw.extend(bytes.fromhex(cleaned))
                except ValueError:
                    raw.extend(payload.encode("utf-8"))
    if not raw:
        return None
    return raw.decode("utf-8")


def extract_blake2b_commitment(record: Any) -> str | None:
    """Extract a `BlakeTwo256` 0x-hex digest from a `CommitmentOf` dict or `NeuronCommitment`."""
    if record is None:
        return None
    if isinstance(record, dict):
        fields = list(((record.get("info") or {}).get("fields")) or [])
    else:
        fields = list(getattr(record, "fields", None) or [])
    for item in _flatten_fields(fields):
        if isinstance(item, dict) and "BlakeTwo256" in item:
            val = _normalize_hex_hash(item["BlakeTwo256"])
            if len(val) == 66:
                return val
    # Also check NeuronCommitment.data rendered as "blaketwo256:0x..."
    data = getattr(record, "data", None) if not isinstance(record, dict) else None
    if isinstance(data, str):
        for line in data.splitlines():
            if line.lower().startswith("blaketwo256:"):
                val = _normalize_hex_hash(line.split(":", 1)[1])
                if len(val) == 66:
                    return val
    return None


def decode_and_verify_endpoint_announcement(
    raw_entry: Any,
    *,
    expected_netuid: int,
    expected_hotkey: str,
    expected_uid: int | None = None,
    expected_task: str | None = None,
) -> dict[str, Any]:
    """Decode and cryptographically verify a miner's on-chain endpoint announcement."""
    text = decode_commitment_text(raw_entry)
    require(bool(text), "Empty commitment payload")
    try:
        doc = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Commitment is not valid JSON: {exc}") from exc
    require(isinstance(doc, dict), "Commitment JSON must be an object")

    required_keys = {"hk", "n", "name", "p", "r", "sig", "t", "u", "v"}
    allowed_keys = required_keys | {"s"}
    require(
        required_keys <= set(doc) <= allowed_keys,
        "Unexpected fields in endpoint announcement",
    )
    require(doc["v"] == 1, "Unsupported announcement schema version")
    require(doc["p"] == ENDPOINT_PROTOCOL, "Unsupported endpoint protocol")
    require(
        type(doc["n"]) is int and doc["n"] == expected_netuid,
        "Announcement netuid does not match target subnet",
    )
    require(
        isinstance(doc["hk"], str) and doc["hk"] == expected_hotkey,
        "Announcement hotkey does not match on-chain commitment owner",
    )
    role = normalize_role(doc["r"])
    require(doc["r"] == role, "Announcement role must use canonical form")
    slot = doc.get("s")
    if slot is not None:
        require(
            isinstance(slot, str)
            and slot in SLOT_TO_ROLE
            and SLOT_TO_ROLE[slot] == role,
            f"Announcement slot {slot!r} does not match role {role!r}",
        )
    require(doc["t"] in TASKS, f"Unsupported announcement task {doc['t']!r}")
    if expected_task is not None:
        require(
            doc["t"] == expected_task,
            f"Announcement task {doc['t']!r} != {expected_task!r}",
        )
    require(
        isinstance(doc["name"], str) and 1 <= len(doc["name"].strip()) <= 32,
        "Invalid miner name in announcement",
    )
    scheme, host, port, normalized_url = _validate_endpoint_url(doc["u"])
    require(doc["u"] == normalized_url, "Noncanonical URL in announcement")

    sig_b64 = doc["sig"]
    require(isinstance(sig_b64, str) and bool(sig_b64), "Missing signature")
    pad = "=" * (-len(sig_b64) % 4)
    try:
        sig_bytes = base64.urlsafe_b64decode(sig_b64 + pad)
    except Exception as exc:
        raise ValueError("Invalid base64url signature in announcement") from exc

    unsigned = {k: v for k, v in doc.items() if k != "sig"}
    pub = bt.sp_core.Keypair(
        ss58_address=expected_hotkey, crypto_type=bt.CRYPTO_SR25519
    )
    require(
        pub.verify(canonical(unsigned), sig_bytes),
        "Invalid SR25519 signature on endpoint announcement",
    )

    return dict(
        slot=slot,
        role=role,
        task=doc["t"],
        name=doc["name"],
        hotkey=expected_hotkey,
        uid=expected_uid,
        url=normalized_url,
        scheme=scheme,
        host=host,
        port=port,
        protocol=doc["p"],
        version=doc["v"],
    )


async def announce_miner_endpoint(
    client: Any,
    wallet: Any,
    *,
    netuid: int,
    role: str,
    task: str,
    external_ip: str,
    port: int,
    name: str,
    slot: str | None = None,
    scheme: str = "http",
    serve_axon: bool = True,
    wait_for_finalization: bool = True,
) -> dict[str, Any]:
    """Publish a miner's signed endpoint commitment (and optional ServeAxon) on Testnet."""
    await assert_not_mainnet(client)
    require(type(netuid) is int and netuid > 0, "netuid must be a positive integer")
    require(type(port) is int and 1 <= port <= 65535, "port must be in 1..65535")
    require(scheme in ("http", "https"), "scheme must be http or https")
    if serve_axon:
        ipaddress.ip_address(external_ip)

    signer = _resolve_hotkey_signer(wallet)
    hotkey_ss58 = signer.ss58_address

    # Verify hotkey is registered on netuid before announcing.
    uid = await client.query(ST.Uids, [netuid, hotkey_ss58])
    require(
        uid is not None,
        f"Miner hotkey {hotkey_ss58} is not registered on netuid {netuid}",
    )
    uid = int(uid)

    formatted_host = f"[{external_ip}]" if ":" in external_ip else external_ip
    url = f"{scheme}://{formatted_host}:{port}"
    payload = encode_endpoint_announcement(
        wallet,
        netuid=netuid,
        role=role,
        slot=slot,
        task=task,
        url=url,
        name=name,
    )
    info, _ = commitment_info(payload)
    commit_call = bt.calls.Commitments.set_commitment(netuid=netuid, info=info)
    commit_res = await client.submit_call(
        commit_call,
        wallet,
        signer="hotkey",
        wait_for_finalization=wait_for_finalization,
    )
    if not commit_res.success:
        raise RuntimeError(
            f"Testnet endpoint commitment failed: {commit_res.message} {commit_res.error}"
        )

    axon_tx = None
    if serve_axon:
        axon_intent = bt.intents.ServeAxon(
            netuid=netuid, ip=external_ip, port=port, protocol=4, version=1
        )
        axon_res = await client.execute(
            axon_intent, wallet, wait_for_finalization=wait_for_finalization
        )
        if not axon_res.success:
            raise RuntimeError(
                f"Testnet serve_axon failed: {axon_res.message} {axon_res.error}"
            )
        axon_tx = dict(
            action="serve_axon",
            block_hash=str(axon_res.block_hash) if axon_res.block_hash else None,
            extrinsic_id=str(axon_res.extrinsic_id) if axon_res.extrinsic_id else None,
        )

    return dict(
        netuid=netuid,
        uid=uid,
        hotkey=hotkey_ss58,
        role=normalize_role(role),
        slot=str(slot) if slot is not None else None,
        task=task,
        name=name,
        url=url,
        payload=payload,
        commitment_tx=dict(
            action="set_commitment",
            block_hash=str(commit_res.block_hash) if commit_res.block_hash else None,
            extrinsic_id=(
                str(commit_res.extrinsic_id) if commit_res.extrinsic_id else None
            ),
        ),
        axon_tx=axon_tx,
    )


async def discover_testnet_peers(
    client: Any,
    netuid: int,
    *,
    task: str | None = None,
    metagraph: Any = None,
    exclude_hotkeys: set[str] | None = None,
) -> dict[str, Any]:
    """Discover and cryptographically verify registered miner endpoints on Testnet.

    Enforces strict hotkey-to-UID binding against the live metagraph and verifies
    every announcement's SR25519 signature, netuid, role, and URL before returning
    a slot-assigned peer map (`"1"`, `"2"` challengers; `"3"`, `"4"` auditors).
    """
    require(type(netuid) is int and netuid > 0, "netuid must be a positive integer")
    if task is not None:
        require(task in TASKS, f"Unsupported task {task!r}")
    mg = metagraph
    if mg is None:
        mg = await client.subnets.metagraph(netuid, commitments=True)
    require(mg is not None, f"Subnet netuid {netuid} does not exist")

    excluded = set(exclude_hotkeys or ())
    verified: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    warnings: list[str] = []

    for neuron in mg.neurons:
        hk = neuron.hotkey
        if hk in excluded:
            continue
        comm = neuron.commitment
        if comm is None:
            comm = (mg.commitments or {}).get(neuron.uid)
        if comm is None:
            continue
        # Ensure commitment belongs to this exact registered UID/hotkey.
        comm_uid = getattr(comm, "uid", neuron.uid)
        if comm_uid is not None and int(comm_uid) != int(neuron.uid):
            skipped.append(
                dict(
                    uid=int(neuron.uid),
                    hotkey=hk,
                    reason="Commitment UID does not match registered neuron UID",
                )
            )
            continue
        try:
            entry = decode_and_verify_endpoint_announcement(
                comm,
                expected_netuid=netuid,
                expected_hotkey=hk,
                expected_uid=int(neuron.uid),
                expected_task=task,
            )
        except ValueError as exc:
            skipped.append(dict(uid=int(neuron.uid), hotkey=hk, reason=str(exc)))
            continue

        entry["commitment_block"] = int(getattr(comm, "block", 0) or 0)
        entry["active"] = bool(neuron.active)
        entry["axon"] = neuron.axon
        if neuron.axon:
            expected_axon = f"{entry['host']}:{entry['port']}"
            entry["axon_matches"] = neuron.axon == expected_axon
            if not entry["axon_matches"]:
                warnings.append(
                    f"UID {neuron.uid} ({hk[:8]}...) axon {neuron.axon} differs from "
                    f"signed commitment endpoint {expected_axon}"
                )
        else:
            entry["axon_matches"] = None
        verified.append(entry)

    # Assign peers deterministically to the 4 contract slots:
    # "1", "2" -> challenge; "3", "4" -> audit.
    peers_by_slot: dict[str, dict[str, Any]] = {}
    used_hotkeys: set[str] = set()

    # First honor explicit slot claims (newest block wins, tie-break by lowest UID).
    explicit_candidates = [p for p in verified if p["slot"] is not None]
    explicit_candidates.sort(key=lambda p: (-p["commitment_block"], p["uid"]))
    for p in explicit_candidates:
        slot = p["slot"]
        if slot in peers_by_slot:
            warnings.append(
                f"Duplicate announcement for slot {slot}: keeping UID "
                f"{peers_by_slot[slot]['uid']}, skipping UID {p['uid']}"
            )
            continue
        peers_by_slot[slot] = p
        used_hotkeys.add(p["hotkey"])

    # Fill any remaining slots from unslotted announcements matching the role.
    unslotted = [
        p for p in verified if p["slot"] is None and p["hotkey"] not in used_hotkeys
    ]
    unslotted.sort(key=lambda p: (-p["commitment_block"], p["uid"]))
    for slot, required_role in SLOT_TO_ROLE.items():
        if slot in peers_by_slot:
            continue
        for p in unslotted:
            if p["hotkey"] in used_hotkeys:
                continue
            if p["role"] == required_role:
                assigned = {**p, "slot": slot}
                peers_by_slot[slot] = assigned
                used_hotkeys.add(p["hotkey"])
                break

    return dict(
        netuid=netuid,
        block=int(mg.block),
        peers=peers_by_slot,
        all_verified=verified,
        skipped=skipped,
        warnings=warnings,
        complete=set(peers_by_slot) == set(SLOT_TO_ROLE),
    )


async def preflight(
    *,
    network: str = TESTNET_NETWORK,
    netuid: int,
    wallet_name: str,
    wallet_hotkey: str,
    wallet_path: str | Path | None = None,
    task: str | None = None,
    min_balance_tao: float = 0.0,
    require_validator_permit: bool = False,
    require_min_peers: int = 0,
    client: Any = None,
    allow_loopback: bool = True,
) -> dict[str, Any]:
    """Verify wallet files, Testnet guard, tTAO balance, NetUID, permit, stake, and peers."""
    label, endpoint = resolve_testnet_endpoint(network, allow_loopback=allow_loopback)
    require(type(netuid) is int and netuid > 0, "netuid must be a positive integer")
    require(
        type(min_balance_tao) in (int, float)
        and math.isfinite(min_balance_tao)
        and min_balance_tao >= 0,
        "min_balance_tao must be a finite non-negative number",
    )

    wallet_info = inspect_wallet_files(wallet_name, wallet_hotkey, wallet_path)
    errors: list[str] = []
    warnings: list[str] = []

    if not wallet_info["hotkey_exists"]:
        errors.append(
            f"Hotkey file missing for wallet={wallet_name!r}, hotkey={wallet_hotkey!r}"
        )
    if not wallet_info["coldkeypub_exists"] and not wallet_info["coldkey_exists"]:
        warnings.append(
            f"Coldkey/coldkeypub missing for wallet={wallet_name!r} "
            "(OK for hotkey-only daemon mounts; balance check skipped)"
        )

    async def _run(c: Any, genesis_hash: str) -> dict[str, Any]:
        finalized = int(await c.finalized_block())
        balance_tao = None
        balance_rao = None
        if wallet_info["coldkey_ss58"]:
            bal = await c.balances.get(wallet_info["coldkey_ss58"])
            balance_rao = int(bal.rao)
            balance_tao = float(bal.tao)
            if balance_tao < min_balance_tao:
                errors.append(
                    f"Testnet tTAO balance {balance_tao:.6f} is below required "
                    f"{min_balance_tao:.6f} tTAO"
                )
        elif min_balance_tao > 0:
            errors.append(
                "Cannot verify minimum tTAO balance because coldkeypub is unavailable"
            )

        subnet_exists = bool(await c.query(ST.NetworksAdded, [netuid]))
        if not subnet_exists:
            errors.append(f"Subnet netuid {netuid} does not exist on {label}")

        commit_reveal = None
        weights_version_key = None
        neuron_info: dict[str, Any] = dict(
            registered=False,
            uid=None,
            active=False,
            validator_permit=False,
            stake_tao=0.0,
            alpha_stake_tao=0.0,
            tao_stake_tao=0.0,
            axon=None,
        )
        discovery: dict[str, Any] = dict(
            peers={}, all_verified=[], skipped=[], warnings=[], complete=False
        )

        if subnet_exists:
            commit_reveal = bool(await c.subnets.commit_reveal_enabled(netuid))
            wv = await c.query(ST.WeightsVersionKey, [netuid])
            weights_version_key = int(wv or 0)
            mg = await c.subnets.metagraph(netuid, commitments=True)
            if mg is None:
                errors.append(f"Metagraph unavailable for netuid {netuid}")
            else:
                hk = wallet_info["hotkey_ss58"]
                neuron = mg.by_hotkey(hk) if hk else None
                if neuron is None:
                    errors.append(
                        f"Hotkey {hk or '<unknown>'} is not registered on netuid {netuid}"
                    )
                else:
                    neuron_info = dict(
                        registered=True,
                        uid=int(neuron.uid),
                        active=bool(neuron.active),
                        validator_permit=bool(neuron.validator_permit),
                        stake_tao=float(neuron.total_stake.tao),
                        alpha_stake_tao=float(neuron.alpha_stake.tao),
                        tao_stake_tao=float(neuron.tao_stake.tao),
                        axon=neuron.axon,
                    )
                    if require_validator_permit and not neuron.validator_permit:
                        errors.append(
                            f"UID {neuron.uid} does not hold a validator permit on netuid {netuid}"
                        )
                    if require_validator_permit and float(neuron.total_stake.tao) <= 0:
                        errors.append(
                            f"UID {neuron.uid} has zero stake on netuid {netuid}"
                        )
                discovery = await discover_testnet_peers(
                    c,
                    netuid,
                    task=task,
                    metagraph=mg,
                    exclude_hotkeys={hk} if hk else None,
                )
                warnings.extend(discovery["warnings"])
                if len(discovery["peers"]) < require_min_peers:
                    errors.append(
                        f"Discovered {len(discovery['peers'])} verified peer slot(s) "
                        f"on netuid {netuid}; need at least {require_min_peers}"
                    )

        return dict(
            ok=len(errors) == 0,
            network=label,
            endpoint=endpoint,
            genesis_hash=genesis_hash,
            block=finalized,
            netuid=netuid,
            subnet_exists=subnet_exists,
            commit_reveal_enabled=commit_reveal,
            weights_version_key=weights_version_key,
            wallet={
                **wallet_info,
                "balance_tao": balance_tao,
                "balance_rao": balance_rao,
            },
            neuron=neuron_info,
            peers=discovery["peers"],
            verified_peer_count=len(discovery["peers"]),
            peers_complete=discovery["complete"],
            invalid_announcements=discovery["skipped"],
            errors=errors,
            warnings=warnings,
            real_tokens=False,
        )

    if client is not None:
        genesis = await assert_not_mainnet(client)
        return await _run(client, genesis)

    async with open_testnet_client(network, allow_loopback=allow_loopback) as (
        c,
        _,
        _,
        genesis,
    ):
        return await _run(c, genesis)


def remap_actor_uids(
    registry: dict[str, str],
    hotkey_to_uid: dict[str, int | None],
    *,
    validator_hotkey: str,
    validator_uid: int | None,
) -> tuple[int, dict[str, int]]:
    """Strictly remap contract actor slots ('1'..'4') to live subnet UIDs."""
    require(
        validator_uid is not None,
        f"Validator hotkey {validator_hotkey} is not registered on subnet",
    )
    v_uid = int(validator_uid)
    require(
        set(registry) == set(SLOT_TO_ROLE) and len(set(registry.values())) == 4,
        "Contract must define four distinct registered actor hotkeys",
    )
    uid_by_actor: dict[str, int] = {}
    for slot in ("1", "2", "3", "4"):
        hk = registry[slot]
        uid = hotkey_to_uid.get(hk)
        require(
            uid is not None,
            f"Miner slot {slot} ({hk}) is not registered on subnet",
        )
        uid_by_actor[slot] = int(uid)
    require(
        len(set(uid_by_actor.values())) == 4,
        "Duplicate miner UIDs detected during remapping",
    )
    require(
        v_uid not in uid_by_actor.values(),
        "Validator UID collides with a miner UID",
    )
    return v_uid, uid_by_actor


def build_weight_vector(
    proposed_weights: dict[str, float],
    uid_by_actor: dict[str, int],
    *,
    burn_uid0_on_zero: bool = False,
) -> tuple[dict[int, float], dict[str, int], bool]:
    """Remap actor-slot weights to live UIDs and quantize to Bittensor u16 weights.

    When `proposed_weights` has zero positive miner payouts and
    `burn_uid0_on_zero=True`, falls back to Affine-style UID-0 burn (`{0: 1.0}`)
    so unearned emissions are burned instead of distributed to non-contributors.
    """
    uid_weights: dict[int, float] = {}
    for slot, weight in proposed_weights.items():
        require(
            type(weight) in (int, float) and math.isfinite(weight) and weight >= 0,
            f"Invalid weight for actor slot {slot!r}: {weight!r}",
        )
        w = float(weight)
        if w <= 0:
            continue
        require(slot in uid_by_actor, f"Unknown actor slot {slot!r} in proposed_weights")
        uid = int(uid_by_actor[slot])
        uid_weights[uid] = uid_weights.get(uid, 0.0) + w

    burned_to_uid0 = False
    if not uid_weights:
        if burn_uid0_on_zero:
            uid_weights = {0: 1.0}
            burned_to_uid0 = True
        else:
            raise ValueError(
                "No nonzero miner weights to submit; pass burn_uid0_on_zero=True "
                "to burn unearned weight to UID 0"
            )

    sorted_uids = sorted(uid_weights)
    sorted_vals = [uid_weights[u] for u in sorted_uids]
    norm_uids, norm_u16 = normalize_u16_weights(sorted_uids, sorted_vals)
    require(bool(norm_uids), "Weight normalization yielded an empty weight vector")
    weights_u16 = {str(u): int(v) for u, v in zip(norm_uids, norm_u16, strict=True)}
    return uid_weights, weights_u16, burned_to_uid0


async def _query_live_uids(
    client: Any, netuid: int, hotkeys: list[str], *, block_hash: str | None = None
) -> dict[str, int | None]:
    kwargs = {"block_hash": block_hash} if block_hash is not None else {}
    values = await asyncio.gather(
        *(client.query(ST.Uids, [netuid, hk], **kwargs) for hk in hotkeys)
    )
    return {
        hk: (int(v) if v is not None else None)
        for hk, v in zip(hotkeys, values, strict=True)
    }


async def publish_testnet_result(
    client: Any,
    wallet: Any,
    doc_or_bundle: dict[str, Any],
    *,
    netuid: int,
    network: str = TESTNET_NETWORK,
    endpoint: str | None = None,
    burn_uid0_on_zero: bool = False,
    wait_for_finalization: bool = True,
    version_key: int | None = None,
    allow_loopback: bool = True,
) -> dict[str, Any]:
    """Remap hotkeys to live Testnet UIDs, submit weights + BLAKE2b-256 commitment.

    Handles both direct weight setting (`SetWeights`) and active commit-reveal
    weight mode (`CommitWeights` / CRv2 timelock) cleanly without mutating or
    weakening `subnet/localchain.py`.
    """
    label, resolved_endpoint = resolve_testnet_endpoint(
        endpoint or network, allow_loopback=allow_loopback
    )
    genesis_hash = await assert_not_mainnet(client)
    require(type(netuid) is int and netuid > 0, "netuid must be a positive integer")

    doc = (
        doc_or_bundle["market"]
        if isinstance(doc_or_bundle, dict) and "market" in doc_or_bundle
        else doc_or_bundle
    )
    result = verify_payload(doc)
    signer = _resolve_hotkey_signer(wallet)
    require(
        signer.ss58_address == doc["validator"],
        "Signing wallet hotkey does not match receipt validator",
    )

    require(
        bool(await client.query(ST.NetworksAdded, [netuid])),
        f"Subnet netuid {netuid} does not exist on {label}",
    )

    registry = doc["contract"]["registry"]
    all_hotkeys = [doc["validator"], *[registry[s] for s in ("1", "2", "3", "4")]]
    live_uids = await _query_live_uids(client, netuid, all_hotkeys)
    validator_uid, uid_by_actor = remap_actor_uids(
        registry,
        live_uids,
        validator_hotkey=doc["validator"],
        validator_uid=live_uids.get(doc["validator"]),
    )

    uid_weights, weights_u16, burned_to_uid0 = build_weight_vector(
        result["proposed_weights"],
        uid_by_actor,
        burn_uid0_on_zero=burn_uid0_on_zero,
    )

    commit_reveal = bool(await client.subnets.commit_reveal_enabled(netuid))
    w_version = (
        int(await client.query(ST.WeightsVersionKey, [netuid]) or 0)
        if version_key is None
        else int(version_key)
    )

    if commit_reveal:
        weights_mode = "commit_reveal"
        weight_intent = bt.intents.CommitWeights(
            netuid=netuid, weights=uid_weights, version_key=w_version
        )
        weight_action = "commit_weights"
    else:
        weights_mode = "direct"
        weight_intent = bt.intents.SetWeights(
            netuid=netuid, weights=uid_weights, version_key=w_version
        )
        weight_action = "set_weights"

    w_res = await client.execute(
        weight_intent, wallet, wait_for_finalization=wait_for_finalization
    )
    if not w_res.success:
        raise RuntimeError(
            f"Testnet {weight_action} failed: {w_res.message} {w_res.error}"
        )

    receipt_anchor_bytes = blake2b(canonical(doc), digest_size=32).digest()
    receipt_anchor_hex = receipt_anchor_bytes.hex()
    commit_call = bt.calls.Commitments.set_commitment(
        netuid=netuid, info={"fields": [{"BlakeTwo256": receipt_anchor_bytes}]}
    )
    c_res = await client.submit_call(
        commit_call,
        wallet,
        signer="hotkey",
        wait_for_finalization=wait_for_finalization,
    )
    if not c_res.success:
        raise RuntimeError(
            f"Testnet set_commitment failed: {c_res.message} {c_res.error}"
        )

    observed_block = int(await client.finalized_block())
    observed_hash = await _read_block_hash(client, observed_block)
    observed_commitment_raw = await client.query(
        bt.storage.Commitments.CommitmentOf,
        [netuid, doc["validator"]],
        block_hash=observed_hash,
    )
    observed_commitment = (
        json.loads(canonical(observed_commitment_raw))
        if observed_commitment_raw is not None
        else None
    )
    observed_raw_weights = None
    if not commit_reveal:
        raw_pairs = await client.query(
            ST.Weights, [netuid, validator_uid], block_hash=observed_hash
        )
        if raw_pairs:
            observed_raw_weights = {str(int(u)): int(v) for u, v in raw_pairs}

    transactions = [
        dict(
            action=weight_action,
            block_hash=str(w_res.block_hash) if w_res.block_hash else None,
            extrinsic_id=str(w_res.extrinsic_id) if w_res.extrinsic_id else None,
        ),
        dict(
            action="commit_certificate_and_ledger",
            block_hash=str(c_res.block_hash) if c_res.block_hash else None,
            extrinsic_id=str(c_res.extrinsic_id) if c_res.extrinsic_id else None,
        ),
    ]

    proof_data = dict(
        network=label,
        endpoint=resolved_endpoint,
        genesis_hash=genesis_hash,
        netuid=netuid,
        validator_hotkey=doc["validator"],
        validator_uid=validator_uid,
        uid_by_actor=uid_by_actor,
        weights_mode=weights_mode,
        burned_to_uid0=burned_to_uid0,
        proposed_weights={str(u): w for u, w in sorted(uid_weights.items())},
        weights_u16=weights_u16,
        weight_version=w_version,
        commitment_blake2b=receipt_anchor_hex,
        receipt_digest=digest(doc),
        transactions=transactions,
        observed_block=observed_block,
        observed_hash=observed_hash,
        observed_weights_u16=observed_raw_weights,
        observed_commitment=observed_commitment,
        real_tokens=False,
    )
    attestation = sign_statement(
        signer, dict(format=TESTNET_FORMAT, testnet=digest(proof_data))
    )
    testnet_proof = {**proof_data, "validator_attestation": attestation}
    return dict(format=TESTNET_FORMAT, market=doc, testnet=testnet_proof)


async def publish_uid0_burn(
    client: Any,
    wallet: Any,
    *,
    netuid: int,
    reason: str,
    network: str = TESTNET_NETWORK,
    endpoint: str | None = None,
    wait_for_finalization: bool = True,
    version_key: int | None = None,
    allow_loopback: bool = True,
) -> dict[str, Any]:
    """Burn 100% weight to UID 0 (Affine-style unearned weight burn) on a frozen/zero round."""
    label, resolved_endpoint = resolve_testnet_endpoint(
        endpoint or network, allow_loopback=allow_loopback
    )
    genesis_hash = await assert_not_mainnet(client)
    require(type(netuid) is int and netuid > 0, "netuid must be a positive integer")
    require(
        isinstance(reason, str) and bool(reason.strip()),
        "Burn reason must be non-empty",
    )
    require(
        bool(await client.query(ST.NetworksAdded, [netuid])),
        f"Subnet netuid {netuid} does not exist on {label}",
    )

    signer = _resolve_hotkey_signer(wallet)
    validator_uid = await client.query(ST.Uids, [netuid, signer.ss58_address])
    require(
        validator_uid is not None,
        f"Validator hotkey {signer.ss58_address} is not registered on netuid {netuid}",
    )
    validator_uid = int(validator_uid)

    uid_weights, weights_u16, burned = build_weight_vector(
        {}, {}, burn_uid0_on_zero=True
    )
    commit_reveal = bool(await client.subnets.commit_reveal_enabled(netuid))
    w_version = (
        int(await client.query(ST.WeightsVersionKey, [netuid]) or 0)
        if version_key is None
        else int(version_key)
    )
    if commit_reveal:
        weights_mode = "commit_reveal"
        intent = bt.intents.CommitWeights(
            netuid=netuid, weights=uid_weights, version_key=w_version
        )
        action = "commit_weights"
    else:
        weights_mode = "direct"
        intent = bt.intents.SetWeights(
            netuid=netuid, weights=uid_weights, version_key=w_version
        )
        action = "set_weights"

    res = await client.execute(
        intent, wallet, wait_for_finalization=wait_for_finalization
    )
    if not res.success:
        raise RuntimeError(
            f"Testnet UID-0 burn {action} failed: {res.message} {res.error}"
        )

    observed_block = int(await client.finalized_block())
    return dict(
        network=label,
        endpoint=resolved_endpoint,
        genesis_hash=genesis_hash,
        netuid=netuid,
        validator_hotkey=signer.ss58_address,
        validator_uid=validator_uid,
        burned_to_uid0=burned,
        reason=reason.strip(),
        weights_mode=weights_mode,
        weights_u16=weights_u16,
        weight_version=w_version,
        observed_block=observed_block,
        transaction=dict(
            action=action,
            block_hash=str(res.block_hash) if res.block_hash else None,
            extrinsic_id=str(res.extrinsic_id) if res.extrinsic_id else None,
        ),
        real_tokens=False,
    )


async def verify_testnet_receipt(
    receipt_doc: dict[str, Any],
    *,
    network: str = TESTNET_NETWORK,
    netuid: int | None = None,
    client: Any = None,
    allow_loopback: bool = True,
) -> dict[str, Any]:
    """Read-only verification of a signed receipt against Bittensor Testnet state.

    Accepts a `benchmark-bounty/testnet-v1` document, a `benchmark-bounty/2`
    bundle (with explicit `netuid`), or a raw signed market receipt (with
    explicit `netuid`). Never loads a wallet or submits any extrinsic.
    """
    testnet_proof = None
    if isinstance(receipt_doc, dict) and receipt_doc.get("format") == TESTNET_FORMAT:
        doc = receipt_doc["market"]
        testnet_proof = receipt_doc["testnet"]
        require(isinstance(testnet_proof, dict), "Missing testnet proof payload")
        require(
            testnet_proof.get("real_tokens") is False,
            "Testnet proof must explicitly mark real_tokens=False",
        )
        proof_unsigned = {
            k: v for k, v in testnet_proof.items() if k != "validator_attestation"
        }
        signed = verify_statement(
            doc["validator"], testnet_proof["validator_attestation"]
        )
        require(
            signed == dict(format=TESTNET_FORMAT, testnet=digest(proof_unsigned)),
            "Invalid validator attestation on testnet proof",
        )
        require(
            testnet_proof["receipt_digest"] == digest(doc)
            and testnet_proof["commitment_blake2b"] == anchor(doc),
            "Testnet proof digest does not match market receipt",
        )
        target_netuid = int(testnet_proof["netuid"]) if netuid is None else int(netuid)
        require(
            target_netuid == int(testnet_proof["netuid"]),
            "Requested netuid differs from signed testnet proof",
        )
        target_network = network or testnet_proof["endpoint"]
    elif isinstance(receipt_doc, dict) and "market" in receipt_doc:
        doc = receipt_doc["market"]
        require(
            netuid is not None,
            "netuid is required when verifying a bundle without a testnet proof section",
        )
        target_netuid = int(netuid)
        target_network = network
    else:
        doc = receipt_doc
        require(
            netuid is not None,
            "netuid is required when verifying a raw market receipt",
        )
        target_netuid = int(netuid)
        target_network = network

    result = verify_payload(doc)
    expected_anchor_hex = anchor(doc)
    label, resolved_endpoint = resolve_testnet_endpoint(
        target_network, allow_loopback=allow_loopback
    )

    async def _verify(c: Any, genesis_hash: str) -> dict[str, Any]:
        if testnet_proof is not None:
            require(
                testnet_proof["genesis_hash"] == genesis_hash,
                "Connected Testnet genesis differs from signed testnet proof",
            )
        require(
            bool(await c.query(ST.NetworksAdded, [target_netuid])),
            f"Subnet netuid {target_netuid} does not exist on {label}",
        )
        finalized = int(await c.finalized_block())
        bh = await _read_block_hash(c, finalized)

        registry = doc["contract"]["registry"]
        all_hotkeys = [doc["validator"], *[registry[s] for s in ("1", "2", "3", "4")]]
        live_uids = await _query_live_uids(c, target_netuid, all_hotkeys, block_hash=bh)
        validator_uid, uid_by_actor = remap_actor_uids(
            registry,
            live_uids,
            validator_hotkey=doc["validator"],
            validator_uid=live_uids.get(doc["validator"]),
        )
        # Reverse UID -> hotkey check at the same finalized block hash.
        reverse_keys = await asyncio.gather(
            *(
                c.query(ST.Keys, [target_netuid, uid], block_hash=bh)
                for uid in [validator_uid, *uid_by_actor.values()]
            )
        )
        require(
            list(reverse_keys) == all_hotkeys,
            "Reverse UID-to-hotkey chain lookup mismatch",
        )

        # Verify validator's BLAKE2b-256 receipt commitment on-chain.
        comm_record = await c.query(
            bt.storage.Commitments.CommitmentOf,
            [target_netuid, doc["validator"]],
            block_hash=bh,
        )
        found_blake2b = extract_blake2b_commitment(comm_record)
        require(
            found_blake2b == "0x" + expected_anchor_hex,
            f"On-chain commitment mismatch: expected 0x{expected_anchor_hex}, "
            f"found {found_blake2b!r}",
        )
        commitment_block = (
            int(comm_record.get("block", 0)) if isinstance(comm_record, dict) else 0
        )

        burned_to_uid0 = bool(
            testnet_proof.get("burned_to_uid0", False) if testnet_proof else False
        )
        expected_uid_weights, _, _ = build_weight_vector(
            result["proposed_weights"],
            uid_by_actor,
            burn_uid0_on_zero=burned_to_uid0,
        )

        commit_reveal = bool(await c.subnets.commit_reveal_enabled(target_netuid))
        raw_pairs = await c.query(
            ST.Weights, [target_netuid, validator_uid], block_hash=bh
        )
        observed_u16 = (
            {int(u): int(v) for u, v in raw_pairs} if raw_pairs else {}
        )
        normalized_weights = None
        weights_status = "unverified"

        if not commit_reveal:
            normalized_weights = verify_weights(expected_uid_weights, observed_u16)
            weights_status = "verified_direct"
        else:
            # In commit-reveal mode, weights may already be revealed in ST.Weights
            # or still queued in TimelockedWeightCommits / CRV3WeightCommitsV2.
            revealed_ok = False
            if observed_u16:
                try:
                    normalized_weights = verify_weights(
                        expected_uid_weights, observed_u16
                    )
                    revealed_ok = True
                    weights_status = "verified_revealed"
                except ValueError:
                    revealed_ok = False
            if not revealed_ok:
                pending = await _has_pending_weight_commit(
                    c, target_netuid, doc["validator"], block=finalized, block_hash=bh
                )
                require(
                    pending,
                    "Commit-reveal is active on subnet, and neither revealed weights "
                    "nor a pending timelocked weight commit was found for validator",
                )
                weights_status = "commit_reveal_pending"

        return dict(
            ok=True,
            mode="testnet read-only",
            network=label,
            endpoint=resolved_endpoint,
            genesis_hash=genesis_hash,
            netuid=target_netuid,
            finalized_block=finalized,
            block_hash=bh,
            validator_hotkey=doc["validator"],
            validator_uid=validator_uid,
            uid_by_actor=uid_by_actor,
            commitment_verified=True,
            commitment_block=commitment_block,
            commitment_blake2b=expected_anchor_hex,
            weights_mode="commit_reveal" if commit_reveal else "direct",
            weights_status=weights_status,
            observed_weights_u16={str(k): v for k, v in observed_u16.items()},
            normalized_weights=normalized_weights,
            real_tokens=False,
        )

    if client is not None:
        genesis = await assert_not_mainnet(client)
        return await _verify(client, genesis)

    async with open_testnet_client(target_network, allow_loopback=allow_loopback) as (
        c,
        _,
        _,
        genesis,
    ):
        return await _verify(c, genesis)


async def _has_pending_weight_commit(
    client: Any,
    netuid: int,
    validator_hotkey: str,
    *,
    block: int | None = None,
    block_hash: str | None = None,
) -> bool:
    """Check pending CRv2/timelocked weight commits using Bittensor v11 reads/maps."""
    # Primary v11 read namespace: client.weights.timelocked_weight_commits(netuid, block=...)
    weights_ns = getattr(client, "weights", None)
    if weights_ns is not None and hasattr(weights_ns, "timelocked_weight_commits"):
        try:
            grouped = await weights_ns.timelocked_weight_commits(netuid, block=block)
            for commits in (grouped or {}).values():
                for entry in commits or []:
                    if isinstance(entry, dict) and entry.get("hotkey") == validator_hotkey:
                        return True
        except Exception:
            pass

    # Fallback: query_map on TimelockedWeightCommits / CRV3WeightCommitsV2 storage maps.
    if hasattr(client, "query_map"):
        for item_name in ("TimelockedWeightCommits", "CRV3WeightCommitsV2"):
            descriptor = getattr(ST, item_name, None)
            if descriptor is None:
                continue
            try:
                rows = await client.query_map(descriptor, [netuid], block=block)
                for _epoch, commits in rows or []:
                    for entry in commits or []:
                        if isinstance(entry, (tuple, list)) and entry and str(entry[0]) == validator_hotkey:
                            return True
                        if isinstance(entry, dict) and entry.get("hotkey") == validator_hotkey:
                            return True
            except Exception:
                continue

    # Legacy hash-based WeightCommits map keyed by [netuid, hotkey].
    kwargs = {"block_hash": block_hash} if block_hash is not None else {}
    weight_commits = getattr(ST, "WeightCommits", None)
    if weight_commits is not None and hasattr(client, "query"):
        try:
            val = await client.query(weight_commits, [netuid, validator_hotkey], **kwargs)
            if val:
                return True
        except Exception:
            pass
    return False


def _cli() -> None:
    parser = argparse.ArgumentParser(
        prog="python -m subnet.testnet",
        description="Bittensor Testnet preflight, peer discovery, and read-only verification.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pre = sub.add_parser("preflight", help="Check wallet, balance, netuid, permit, and peers")
    p_pre.add_argument("--network", default=TESTNET_NETWORK)
    p_pre.add_argument("--netuid", type=int, required=True)
    p_pre.add_argument("--wallet-name", required=True)
    p_pre.add_argument("--wallet-hotkey", required=True)
    p_pre.add_argument("--wallet-path", type=Path, default=None)
    p_pre.add_argument("--task", choices=TASKS, default=None)
    p_pre.add_argument("--min-balance", type=float, default=0.0)
    p_pre.add_argument("--require-permit", action="store_true")
    p_pre.add_argument("--require-min-peers", type=int, default=0)

    p_disc = sub.add_parser("discover", help="Discover signed miner endpoints on Testnet")
    p_disc.add_argument("--network", default=TESTNET_NETWORK)
    p_disc.add_argument("--netuid", type=int, required=True)
    p_disc.add_argument("--task", choices=TASKS, default=None)
    p_disc.add_argument("--out", type=Path, default=None)

    p_ver = sub.add_parser("verify", help="Read-only receipt verification against Testnet")
    p_ver.add_argument("--receipt", type=Path, required=True)
    p_ver.add_argument("--network", default=TESTNET_NETWORK)
    p_ver.add_argument("--netuid", type=int, default=None)

    args = parser.parse_args()

    if args.cmd == "preflight":
        report = asyncio.run(
            preflight(
                network=args.network,
                netuid=args.netuid,
                wallet_name=args.wallet_name,
                wallet_hotkey=args.wallet_hotkey,
                wallet_path=args.wallet_path,
                task=args.task,
                min_balance_tao=args.min_balance,
                require_validator_permit=args.require_permit,
                require_min_peers=args.require_min_peers,
            )
        )
        print(json.dumps(report, indent=2, ensure_ascii=False))
        if not report["ok"]:
            raise SystemExit(1)
        return

    if args.cmd == "discover":
        async def _do_discover():
            async with open_testnet_client(args.network) as (c, _, _, _):
                return await discover_testnet_peers(c, args.netuid, task=args.task)

        report = asyncio.run(_do_discover())
        if args.out:
            args.out.write_text(
                json.dumps(report["peers"], indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    if args.cmd == "verify":
        doc = json.loads(args.receipt.read_bytes())
        report = asyncio.run(
            verify_testnet_receipt(doc, network=args.network, netuid=args.netuid)
        )
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return


if __name__ == "__main__":
    try:
        _cli()
    except (ValueError, RuntimeError, OSError, KeyError, bt.http_auth.AuthError) as exc:
        print(f"Testnet command failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
