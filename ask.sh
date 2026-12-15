#!/bin/bash
# One answer from the uncensored 14.7GB build or its low-memory split. Settings: see launch-common.sh.
# Examples:  ./ask.sh "What is 17 times 23?"        MAX_TOKENS=800 ./ask.sh "..." --thinking
DIR="$(cd "$(dirname "$0")" && pwd)"
. "$DIR/launch-common.sh"
exec "$DIR/venv/bin/lamq" generate "$MODEL" --device "$DEVICE" "${ROUTER[@]}" --no-mtp -p "$1" \
  --max-tokens "${MAX_TOKENS:-512}" --stats "${@:2}"
