#!/bin/bash
# Local server that speaks the OpenAI chat API, reachable from this machine only (127.0.0.1).
#   ./serve.sh            then point a client at http://127.0.0.1:8080/v1
#   ./serve.sh --ui       also serves a chat page at http://127.0.0.1:8080/
# PORT sets the port (default 8080). EFFORT sets thinking: none (default), low, medium, high.
# Other settings (MODEL, DEVICE, STRENGTH): see launch-common.sh.
DIR="$(cd "$(dirname "$0")" && pwd)"
. "$DIR/launch-common.sh"
exec "$DIR/venv/bin/lamq" serve "$MODEL" --device "$DEVICE" "${ROUTER[@]}" --no-mtp \
  --reasoning-effort "${EFFORT:-none}" --host 127.0.0.1 --port "${PORT:-8080}" "$@"
