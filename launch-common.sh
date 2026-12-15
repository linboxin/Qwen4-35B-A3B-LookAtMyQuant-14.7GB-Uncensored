# Shared by chat.sh, ask.sh and serve.sh: picks the model folder, the device and the edit strength.
#   MODEL        folder of the build to run. Default: model-5.3GB-split if it exists, otherwise model-14.7GB.
#   DEVICE       mlx (Apple Silicon) or cuda (NVIDIA). Default: mlx on a Mac, cuda elsewhere.
#   STRENGTH     how strongly the edit is applied: 1.0 (default), 0.7 (milder), 0 (the original model).
#   ROUTER_MODE  split build only; default stock, the router that matches the full 14.7GB build.
if [ -z "${MODEL:-}" ]; then
  if [ -d "$DIR/model-5.3GB-split" ]; then MODEL="$DIR/model-5.3GB-split"; else MODEL="$DIR/model-14.7GB"; fi
fi
[ -d "$MODEL" ] || { echo "Model folder not found: $MODEL (see README, Set it up)"; exit 1; }
case "$(uname -s)" in Darwin) DEFDEV=mlx ;; *) DEFDEV=cuda ;; esac
DEVICE="${DEVICE:-$DEFDEV}"
ROUTER=()
[ -f "$MODEL/layer_00_cold.bin" ] && ROUTER=(--router-mode "${ROUTER_MODE:-stock}")
export LAMQ_ABLATE="$DIR/addon/ablate.safetensors"
export LAMQ_ABLATE_SCALE="${STRENGTH:-1.0}"
