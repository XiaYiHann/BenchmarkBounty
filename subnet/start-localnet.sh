#!/usr/bin/env bash
# A disposable single-authority Subtensor development node on Linux x86_64.
# Re-running this script always creates a fresh state directory.
set -euo pipefail
umask 077
if [[ "$(uname -s)-$(uname -m)" != "Linux-x86_64" ]]; then
  echo 'The pinned localnet binary needs Linux x86_64. The signed HTTP demo runs without a node.' >&2
  exit 2
fi
rpc_port=${1:-19644}
if ! [[ "$rpc_port" =~ ^[1-9][0-9]{3,4}$ ]] || ((rpc_port < 1024 || rpc_port > 45535)); then
  echo 'Choose an RPC port from 1024 through 45535. The P2P listener uses that port plus 20000.' >&2
  exit 2
fi
cd "$(dirname "$0")/.."
mkdir -p .scratch
work=$(mktemp -d "$PWD/.scratch/subtensor.XXXXXXXX")
state=$work/state
layer_sha=962f0aaf3d79a8b0bc5aedb8beb9909416019fc874cdbe78a9d17c2c679799cf
bin_sha=5bbdd93ad7e7e38a3b714796e8bd6c95521ecbc600381adae4c4d15b33d369ee
layer=${BB_NODE_LAYER:-"$work/node.tgz"}
if [[ -z "${BB_NODE_LAYER:-}" ]]; then
  command -v crane >/dev/null || { echo 'Install crane or supply the verified layer via BB_NODE_LAYER.' >&2; exit 2; }
  mkdir "$work/anonymous"
  DOCKER_CONFIG="$work/anonymous" crane blob "ghcr.io/raofoundation/subtensor-localnet@sha256:$layer_sha" > "$layer"
fi
printf '%s  %s\n' "$layer_sha" "$layer" | sha256sum --check
entry=target/fast-runtime/release/node-subtensor
tar -xOf "$layer" "$entry" > "$work/node-subtensor"
node=$work/node-subtensor
printf '%s  %s\n' "$bin_sha" "$node" | sha256sum --check
chmod 700 "$node"
export RAYON_NUM_THREADS=2 TOKIO_WORKER_THREADS=2
unset SUBTENSOR_LOCALNET_RUNTIME_WASM
"$node" key generate-node-key --chain dev --base-path "$state"
echo "Development state at $state. Loopback RPC on $rpc_port. Press Ctrl+C to stop."
exec "$node" --chain dev --one --validator --force-authoring \
  --no-mdns --no-telemetry --no-prometheus --offchain-worker never \
  --rpc-methods Safe --rpc-port "$rpc_port" --listen-addr "/ip4/127.0.0.1/tcp/$((rpc_port+20000))" \
  --state-pruning archive-canonical --blocks-pruning archive --base-path "$state"
