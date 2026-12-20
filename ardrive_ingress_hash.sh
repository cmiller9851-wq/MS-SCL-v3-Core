#!/bin/bash
# ArDrive ingress upload. Wallet is supplied by the operator, never committed.
set -euo pipefail

: "${ARDRIVE_WALLET_FILE:?Set ARDRIVE_WALLET_FILE to your wallet file path (outside the repo)}"
: "${ARDRIVE_PARENT_FOLDER_ID:?Set ARDRIVE_PARENT_FOLDER_ID}"
PAYLOAD="${ARDRIVE_PAYLOAD:-NCIS_BINDING_PAYLOAD.json}"

[ -f "$ARDRIVE_WALLET_FILE" ] || { echo "wallet file not found" >&2; exit 1; }
[ -f "$PAYLOAD" ] || { echo "payload not found: $PAYLOAD" >&2; exit 1; }
command -v ardrive >/dev/null || { echo "ardrive CLI not installed" >&2; exit 1; }
case "$(cd "$(dirname "$ARDRIVE_WALLET_FILE")" && pwd)" in
  "$(pwd)"|"$(pwd)"/*) echo "refusing wallet file inside the repo" >&2; exit 1 ;;
esac

ardrive upload-file \
  --local-path "$PAYLOAD" \
  --parent-folder-id "$ARDRIVE_PARENT_FOLDER_ID" \
  --wallet-file "$ARDRIVE_WALLET_FILE" \
  --dest-file-name "${ARDRIVE_DEST_NAME:-GROK_NEURAL_BINDING_HASH_2026.json}" \
  --content-type "application/json" \
  --tag-name "Protocol-Status" --tag-value "Sovereign-Uncontested"
