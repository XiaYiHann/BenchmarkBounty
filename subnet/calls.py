"""Strict read-only checks for the pinned runtime's decoded extrinsics."""

import asyncio
import re

from subnet.tasks import require

# These are runtime calls in the recorded fast-runtime build. The SDK's
# SetWeights intent resolves to set_mechanism_weights for mechanism zero.
CALLS = {
    "register_network": ("SubtensorModule", "register_network"),
    "local_round_settings": ("Utility", "batch_all"),
    "set_subnet_identity": ("SubtensorModule", "set_subnet_identity"),
    **{
        f"register_miner_{slot}": ("SubtensorModule", "pow_register")
        for slot in range(1, 5)
    },
    "restore_registration": ("Utility", "batch_all"),
    "start_call": ("SubtensorModule", "start_call"),
    "development_stake": ("SubtensorModule", "add_stake"),
    "set_weights": ("SubtensorModule", "set_mechanism_weights"),
    "commit_certificate_and_ledger": ("Commitments", "set_commitment"),
}
SETTINGS = [
    "force_set_balance",
    "sudo_set_admin_freeze_window",
    "sudo_set_tx_rate_limit",
    "sudo_set_owner_hparam_rate_limit",
    "sudo_set_min_difficulty",
    "sudo_set_difficulty",
    "sudo_set_network_pow_registration_allowed",
    "sudo_set_network_registration_allowed",
    "sudo_set_max_registrations_per_block",
    "sudo_set_min_allowed_weights",
    "sudo_set_weights_set_rate_limit",
    "sudo_set_commit_reveal_weights_enabled",
    "sudo_set_tempo",
]


def arguments(call):
    return {a["name"]: a["value"] for a in call["call_args"]}


def check_call(bundle, tx, block, owner):
    """Match block, slot, signer, operation and the parameters defining this order."""
    h, i = map(int, tx["extrinsic_id"].split("-"))
    action = tx["action"]
    n = bundle["chain"]["binding"]["netuid"]
    validator = bundle["market"]["validator"]
    require(
        block is not None and block.hash == tx["block_hash"] and block.number == h,
        f"Unexpected block for {action}",
    )
    require(
        i < len(block.extrinsics) and block.extrinsics[i],
        f"Missing included call for {action}",
    )
    e = block.extrinsics[i]
    call = e["call"]
    require(
        (call["call_module"], call["call_function"]) == CALLS[action],
        f"Wrong runtime call for {action}",
    )
    require(
        re.fullmatch(r"0x[0-9a-f]{64}", e["extrinsic_hash"]), "Missing extrinsic hash"
    )
    a = arguments(call)
    if action.startswith("register_miner_"):
        slot = action.rsplit("_", 1)[1]
        require(
            a["hotkey"] == bundle["market"]["contract"]["registry"][slot],
            "Miner registration mismatch",
        )
    elif action in {"set_weights", "commit_certificate_and_ledger"}:
        require(e["address"] == validator, "Validation call signer mismatch")
    else:
        require(e["address"] == owner, "Inconsistent development owner")
    if action == "register_network":
        require(a["hotkey"] == validator, "Owner hotkey mismatch")
    elif action in {"local_round_settings", "restore_registration"}:
        inner = []
        for wrapper in a["calls"]:
            require(
                (wrapper["call_module"], wrapper["call_function"]) == ("Sudo", "sudo"),
                "Unexpected batch entry",
            )
            entry = arguments(wrapper)["call"]
            inner.append(entry["call_function"])
            values = arguments(entry)
            require(values.get("netuid", n) == n, "Settings target a different subnet")
        expected = (
            SETTINGS
            if action == "local_round_settings"
            else ["sudo_set_network_registration_allowed"]
        )
        require(inner == expected, "Unexpected development settings")
    else:
        require(a.get("netuid") == n, "Different NetUID in decoded call")
    if action == "set_subnet_identity":
        require(
            a["subnet_name"] == bundle["chain"]["identity"]["subnet_name"]
            and a["github_repo"] == bundle["chain"]["identity"]["github_repo"],
            "Identity fields differ",
        )
    if action == "development_stake":
        require(
            a["hotkey"] == validator and a["amount_staked"] == 1000 * 10**9,
            "Wrong development stake",
        )
    if action == "set_weights":
        row = dict(zip(map(str, a["dests"]), a["weights"], strict=True))
        require(
            a["mecid"] == 0
            and a["version_key"] == bundle["chain"]["weight_version"]
            and len(row) == len(a["dests"])
            and row == bundle["chain"]["raw_u16"],
            "Decoded weights differ from storage",
        )
    if action == "commit_certificate_and_ledger":
        require(
            a["info"] == bundle["chain"]["commitment"]["info"],
            "Payload differs from the stored commitment",
        )
    return dict(
        action=action,
        extrinsic_id=tx["extrinsic_id"],
        hash=e["extrinsic_hash"],
        signer=e["address"],
        module=call["call_module"],
        function=call["call_function"],
    )


async def inspect_calls(client, bundle):
    """Read decoded block bodies only when the operator asks for archive validation."""
    semaphore = asyncio.Semaphore(3)
    entries = bundle["chain"]["transactions"]

    async def lookup(tx):
        async with semaphore:
            return await client.block_info(int(tx["extrinsic_id"].split("-")[0]))

    blocks = await asyncio.gather(*(lookup(tx) for tx in entries))
    first = int(entries[0]["extrinsic_id"].split("-")[1])
    owner = blocks[0].extrinsics[first]["address"]
    checked = [
        check_call(bundle, tx, block, owner)
        for tx, block in zip(entries, blocks, strict=True)
    ]
    require(len({x["hash"] for x in checked}) == len(entries), "Reused transaction")
    require(
        len({x["signer"] for x in checked if x["action"].startswith("register_miner_")})
        == 4,
        "Expected distinct miner registration accounts",
    )
    return checked
