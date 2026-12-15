#!/bin/bash
# Interactive chat with the uncensored 14.7GB build of Qwen4-35B-A3B (LookAtMyQuant).
# Settings (MODEL, DEVICE, STRENGTH) are described in launch-common.sh.
# Examples:  ./chat.sh        ./chat.sh --thinking        STRENGTH=0 ./chat.sh
DIR="$(cd "$(dirname "$0")" && pwd)"
. "$DIR/launch-common.sh"
exec "$DIR/venv/bin/lamq" chat "$MODEL" --device "$DEVICE" --no-mtp --stats "$@"
