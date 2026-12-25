# Bittensor Testnet Deployment Runbook

Deploy BenchmarkBounty as standalone multi-host TCP daemons on Bittensor Testnet (`wss://test.finney.opentensor.ai:443`) using `bittensor 11.3.11` and `btcli`.

> **Safety Boundary (Hard Mainnet Guard):** [subnet/testnet.py](../subnet/testnet.py) explicitly refuses `finney`, `mainnet`, `archive`, and any non-testnet public WebSocket endpoint, and verifies after connecting that the chain genesis hash does **not** match Bittensor Finney mainnet (`FINNEY_GENESIS_HASH`). Testnet `tTAO` carries zero real-world monetary value (`real_tokens: false`), and local devnet safety in [subnet/localchain.py](../subnet/localchain.py) remains untouched.

---

## Prerequisites

1. **Python 3.12+** with project dependencies installed (`bittensor==11.3.11`, `btcli` in `.venv/bin/`).
2. **Time Synchronization (NTP):** Bittensor v11 HTTP auth (`bt.http_auth`) enforces a ±2s clock skew and 10s nonce freshness window across validator and miner hosts. Ensure `chronyd` or `systemd-timesyncd` is active on every host.
3. **Network Reachability:** Each standalone miner host needs one inbound TCP port open (for example `8101`–`8104`, or TLS-terminated reverse proxy `https://...`). Keep `/metrics` restricted to internal/loopback scrapers if desired.
4. **Key Hygiene:** Never place encrypted coldkey private files on internet-facing miner hosts. Hotkey-only wallets suffice for HTTP signing, `Commitments.set_commitment`, `ServeAxon`, `SetWeights`, and `CommitWeights`.

---

## 1. Create Testnet Wallets

Create separate coldkeys/hotkeys for the subnet owner/validator and the four miner roles (two challengers, two auditors). Use a dedicated `--wallet-path` if you want to isolate testnet keys from `~/.bittensor/wallets`.

```bash
# Subnet owner & validator coldkey + hotkey
btcli wallet create --wallet owner --wallet-hotkey validator

# Four distinct miner hotkeys (separate coldkeys recommended for honest separation)
btcli wallet create --wallet miner1 --wallet-hotkey challenger-1
btcli wallet create --wallet miner2 --wallet-hotkey challenger-2
btcli wallet create --wallet miner3 --wallet-hotkey auditor-1
btcli wallet create --wallet miner4 --wallet-hotkey auditor-2
```

Record each SS58 address (`btcli wallet list`). Keep coldkeys off miner VMs once registration is complete; copy only `hotkeys/<hotkey_name>` (and optionally `coldkeypub.txt`) to runtime hosts.

---

## 2. Acquire Testnet TAO (`tTAO`)

1. Join the official Bittensor Discord or consult the [Bittensor Testnet documentation](https://docs.bittensor.com/) for the current Testnet faucet channel/instructions.
2. Request `tTAO` for the `owner` coldkey (enough to cover subnet creation lock cost + validator stake + tx fees) and minimal `tTAO` for `miner1`–`miner4` coldkeys (to cover subnet burn registration fees).
3. Verify balances on Testnet:

```bash
btcli wallet balance --network test --wallet owner
```

---

## 3. Create & Register the Subnet on Testnet

Check the current subnet creation cost, create the subnet on `--network test`, wait for the post-registration start window, and activate emissions:

```bash
# 1. Check current Testnet subnet creation lock cost
btcli subnets create-cost --network test

# 2. Register a new subnet (note the returned NETUID)
btcli subnet create --network test --wallet owner --wallet-hotkey validator

# 3. Check start readiness, then activate emissions once eligible
export NETUID=<YOUR_TESTNET_NETUID>
btcli hparams check-start --network test --netuid "$NETUID"
btcli hparams start --network test --netuid "$NETUID" --wallet owner
```

Register the validator hotkey (if distinct from the owner hotkey) and all four miner hotkeys on `NETUID`, then stake `tTAO` on the validator hotkey so it earns a validator permit:

```bash
# Register the four miners on Testnet
btcli subnet register --network test --netuid "$NETUID" --wallet miner1 --wallet-hotkey challenger-1
btcli subnet register --network test --netuid "$NETUID" --wallet miner2 --wallet-hotkey challenger-2
btcli subnet register --network test --netuid "$NETUID" --wallet miner3 --wallet-hotkey auditor-1
btcli subnet register --network test --netuid "$NETUID" --wallet miner4 --wallet-hotkey auditor-2

# Stake tTAO onto the validator hotkey to obtain a validator permit
btcli stake add --network test --netuid "$NETUID" --wallet owner --wallet-hotkey validator --amount 100
```

---

## 4. Run Testnet Preflight

Before launching daemons, verify wallet files, `tTAO` balance, `NETUID` existence, validator permit, stake, commit-reveal mode, and registered peers using [subnet/testnet.py](../subnet/testnet.py):

```bash
python -m subnet.testnet preflight \
  --network test \
  --netuid "$NETUID" \
  --wallet-name owner \
  --wallet-hotkey validator \
  --task vsr-math500 \
  --require-permit
```

`preflight` exits `0` when all checks pass and prints a JSON diagnostic report including `genesis_hash`, `commit_reveal_enabled`, `weights_version_key`, validator UID/permit/stake, and any already-verified peers.

---

## 5. Start 4 Standalone Miner Daemons

Launch each miner on its own host (or distinct TCP port) using [subnet/node.py](../subnet/node.py). Passing `--announce` publishes an SR25519-signed `bb-node/1` endpoint commitment via `Commitments.set_commitment` (and `ServeAxon`) bound to the registered hotkey and `NETUID`:

```bash
# Host 1 — Challenger 1 (slot 1)
python -m subnet.node miner \
  --role challenger --slot 1 --name challenger-1 \
  --task vsr-math500 \
  --host 0.0.0.0 --port 8101 \
  --wallet-name miner1 --wallet-hotkey challenger-1 \
  --network test --netuid "$NETUID" --external-ip <HOST1_PUBLIC_IP> --announce

# Host 2 — Challenger 2 (slot 2)
python -m subnet.node miner \
  --role challenger --slot 2 --name challenger-2 \
  --task vsr-math500 \
  --host 0.0.0.0 --port 8102 \
  --wallet-name miner2 --wallet-hotkey challenger-2 \
  --network test --netuid "$NETUID" --external-ip <HOST2_PUBLIC_IP> --announce

# Host 3 — Auditor 1 (slot 3)
python -m subnet.node miner \
  --role auditor --slot 3 --name auditor-1 \
  --task vsr-math500 \
  --host 0.0.0.0 --port 8103 \
  --wallet-name miner3 --wallet-hotkey auditor-1 \
  --network test --netuid "$NETUID" --external-ip <HOST3_PUBLIC_IP> --announce

# Host 4 — Auditor 2 (slot 4)
python -m subnet.node miner \
  --role auditor --slot 4 --name auditor-2 \
  --task vsr-math500 \
  --host 0.0.0.0 --port 8104 \
  --wallet-name miner4 --wallet-hotkey auditor-2 \
  --network test --netuid "$NETUID" --external-ip <HOST4_PUBLIC_IP> --announce
```

Inspect miner health and Prometheus metrics at any time:

```bash
curl -s http://<HOST1_PUBLIC_IP>:8101/healthz | python -m json.tool
curl -s http://<HOST1_PUBLIC_IP>:8101/metrics
```

Verify that all four signed announcements are discoverable and bound to live Testnet UIDs:

```bash
python -m subnet.testnet discover --network test --netuid "$NETUID" --task vsr-math500
```

---

## 6. Run the Standalone Validator

### Option A: Single-Shot Round + On-Chain Weights & Commitment

Discovers the four signed peers from Testnet, executes the 6-stage signed HTTP protocol (`commit -> reveal -> audit v1 -> repair gate -> audit v2 -> settle`), writes the portable `subnet.proof`-verifiable receipt (`receipt.json`), and submits live-UID-remapped weights + BLAKE2b-256 receipt commitment on Testnet (`receipt.testnet.json`):

```bash
python -m subnet.node validator \
  --task vsr-math500 \
  --network test --netuid "$NETUID" \
  --wallet-name owner --wallet-hotkey validator \
  --budget 100 \
  --set-weights \
  --burn-uid0-on-zero \
  --out ./receipt.json
```

Notes on weight submission:
- **Commit-Reveal / CRv2:** If `CommitRevealWeightsEnabled` is active on `NETUID`, `publish_testnet_result` automatically uses `bt.intents.CommitWeights` (timelocked CRv2 commit) instead of direct `SetWeights`, and records `weights_mode: "commit_reveal"`.
- **Affine-Style UID-0 Burn (`--burn-uid0-on-zero`):** If a round yields zero payable miner weights, unearned weight is burned to UID `0` rather than distributed to non-contributors.

### Option B: Continuous Epoch Loop Daemon

Run the validator continuously across epochs with Prometheus telemetry on loopback and graceful `SIGTERM` / `SIGINT` shutdown:

```bash
python -m subnet.node validator \
  --task vsr-math500 \
  --network test --netuid "$NETUID" \
  --wallet-name owner --wallet-hotkey validator \
  --budget 100 \
  --set-weights \
  --burn-uid0-on-zero \
  --loop --interval 300 \
  --metrics-host 127.0.0.1 --metrics-port 9100 \
  --out ./receipts/
```

### Option C: Multi-Host Static Peer File (Without On-Chain Discovery)

For private/staging multi-host runs without on-chain discovery, start miners with `--ephemeral-key` (or wallet keys without `--announce`), put their URLs and hotkeys into `peers.json`, and run:

```bash
python -m subnet.node validator \
  --task vsr-math500 \
  --peers ./peers.json \
  --budget 100 \
  --out ./receipt.json
```

---

## 7. Verify Receipt, On-Chain Commitment & Weights

1. **Offline cryptographic verification** of the signed market transcript, dual audits, repair gate, and settlement (using [subnet/proof.py](../subnet/proof.py)):

```bash
python -m subnet --verify ./receipt.json
```

2. **Read-only Testnet chain verification** comparing the signed receipt against live Testnet UIDs, the validator's on-chain `BlakeTwo256` commitment, and on-chain u16 weights (or pending CRv2 commit):

```bash
python -m subnet.testnet verify \
  --receipt ./receipt.testnet.json \
  --network test
```

No wallet or private key is required for verification.

---

## Troubleshooting

| Symptom | Cause & Fix |
| --- | --- |
| `MainnetGuardError` | `--network` resolved to `finney`, `mainnet`, `archive`, or a non-test host. Use `--network test` or `wss://test.finney.opentensor.ai:443`. |
| HTTP `401` / `StaleRequest` | Clock drift exceeds ±2s between validator and miner. Sync NTP on all hosts and check `bb_auth_failures_total` on `/metrics`. |
| `weights_status: "commit_reveal_pending"` | Subnet has `CommitRevealWeightsEnabled=True`. Wait for the subnet reveal epoch and re-run `python -m subnet.testnet verify`. |
| `Incomplete Testnet peer set` | Fewer than 4 valid, registered, signed miner commitments found for the task. Run `python -m subnet.testnet discover` and check `skipped`. |
| Missing validator permit | Stake additional `tTAO` onto the validator hotkey and wait one tempo, then re-run `preflight --require-permit`. |
