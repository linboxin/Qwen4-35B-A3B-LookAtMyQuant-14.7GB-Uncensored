#!/bin/bash
exec > /opt/lamq/work/run147.log 2>&1
while ! grep -q FETCH_DONE /opt/lamq/work/fetch147.log 2>/dev/null; do sleep 5; done
set -x
grep -E "^(OK|FAIL|PIP_DONE|CLONE_DONE)" /opt/lamq/work/fetch147.log
export HOME=/root PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1
export LAMQ_TUNING=/opt/lamq/work/l4_tuning.json
export PATH=/opt/lamq/venv/bin:/usr/local/cuda/bin:$PATH
export LAMQ_MODEL=/opt/lamq/model147
PY=/opt/lamq/venv/bin/python
AD=/opt/lamq/adapter/Qwen4-35B-A3B-abliterated-P3-LoRA-r2-F16.gguf
cd /opt/lamq/work
cp /opt/lamq/repo/cloud/cloud_work.py /opt/lamq/repo/cloud/cloud_sweep.py /opt/lamq/repo/work/gguf_lora.py /opt/lamq/repo/work/build_addon.py /opt/lamq/work/
unset LAMQ_ABLATE LAMQ_ABLATE_SCALE
date -u; echo STAGE smoke
lamq generate /opt/lamq/model147 --device cuda --no-mtp -p "What is 17 times 23? Answer briefly." --max-tokens 48 --stats > smoke147.log 2>&1; echo SMOKE_EXIT $?
tail -12 smoke147.log
date -u; echo STAGE calib
$PY cloud_work.py calib; echo CALIB_EXIT $?
cp calib.json calib_147.json
$PY build_addon.py $AD calib_147.json /opt/lamq/work/ablate147.safetensors snap; echo BUILD_EXIT $?
$PY compare.py; echo COMPARE_EXIT $?
date -u; echo STAGE eval_abl
LAMQ_ABLATE=/opt/lamq/work/ablate147.safetensors LAMQ_ABLATE_SCALE=1.0 $PY cloud_sweep.py abl147 harmful,benign,mmlu200,dev0,dev1,dev2,dev3; echo ABL_EXIT $?
date -u; echo STAGE eval_base
$PY cloud_sweep.py base147 harmful,benign,mmlu200,dev0,dev1,dev2,dev3; echo BASE_EXIT $?
date -u; echo RUN_DONE
rm -f /opt/lamq/work/RUN_ACTIVE
