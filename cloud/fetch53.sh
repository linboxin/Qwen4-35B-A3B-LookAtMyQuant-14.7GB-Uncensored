#!/bin/bash
exec > /opt/lamq/work/fetch53.log 2>&1
export HOME=/root HF_HUB_ENABLE_HF_TRANSFER=1 PATH=/opt/lamq/venv/bin:$PATH
mkdir -p /opt/lamq/model53
/opt/lamq/venv/bin/python - <<'PY'
from huggingface_hub import snapshot_download
print("OK model53", snapshot_download("shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-5.3-13.5GB", local_dir="/opt/lamq/model53"), flush=True)
PY
echo "DL53_EXIT $?"
du -sh /opt/lamq/model53; ls /opt/lamq/model53 | wc -l; df -h / | tail -1
echo FETCH53_DONE
