# Shared by chat.sh, ask.sh and serve.sh: picks the model folder, the device and the edit strength.
#   MODEL     folder of the build to run. Default: model-14.7GB next to these scripts.
#   DEVICE    mlx (Apple Silicon) or cuda (NVIDIA). Default: mlx on a Mac, cuda elsewhere.
#   STRENGTH  how strongly the edit is applied: 1.0 (default), 0.7 (milder), 0 (the original model).
MODEL="${MODEL:-$DIR/model-14.7GB}"
[ -d "$MODEL" ] || { echo "Model folder not found: $MODEL (see README, Set it up)"; exit 1; }
case "$(uname -s)" in Darwin) DEFDEV=mlx ;; *) DEFDEV=cuda ;; esac
DEVICE="${DEVICE:-$DEFDEV}"
export LAMQ_ABLATE="$DIR/addon/ablate.safetensors"
export LAMQ_ABLATE_SCALE="${STRENGTH:-1.0}"
