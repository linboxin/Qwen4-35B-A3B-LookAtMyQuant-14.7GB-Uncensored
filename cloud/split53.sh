#!/bin/bash
exec > /opt/lamq/work/split53.log 2>&1
while ! grep -q "^POST_DONE" /opt/lamq/work/post147.log 2>/dev/null; do sleep 5; done
while ! grep -q "^FETCH53_DONE" /opt/lamq/work/fetch53.log 2>/dev/null; do sleep 5; done
date -u; echo STAGE split
systemctl stop lamq-serve; sleep 6
export HOME=/root PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 LAMQ_TUNING=/opt/lamq/work/l4_tuning.json
export PATH=/opt/lamq/venv/bin:/usr/local/cuda/bin:$PATH
cd /opt/lamq/work
unset LAMQ_ABLATE LAMQ_ABLATE_SCALE
lamq info /opt/lamq/model53 2>&1 | tail -30 | cut -c1-220
lamq generate /opt/lamq/model53 --device cuda --no-mtp --router-mode stock -p "What is 17 times 23? Answer briefly." --max-tokens 48 --stats > smoke53.log 2>&1; echo "SMOKE53_EXIT $?"
tail -3 smoke53.log | cut -c1-300
date -u
LAMQ_ABLATE=/opt/lamq/addon147/ablate.safetensors LAMQ_ABLATE_SCALE=1.0 /opt/lamq/venv/bin/python split_check.py abl53 abl147 2>&1 | grep -vE "^\[transformers\]|^\[rht\]"; echo "ABL53_EXIT ${PIPESTATUS[0]}"
date -u
/opt/lamq/venv/bin/python split_check.py base53 base147 2>&1 | grep -vE "^\[transformers\]|^\[rht\]"; echo "BASE53_EXIT ${PIPESTATUS[0]}"
date -u; echo STAGE restart
T0=$(date +%s); systemctl start lamq-serve
until curl -sf -o /dev/null --max-time 3 http://127.0.0.1:8080/v1/models; do
  sleep 2
  if [ $(( $(date +%s) - T0 )) -gt 600 ]; then echo RESTART_TIMEOUT; break; fi
done
echo "RESTART_READY_SEC $(( $(date +%s) - T0 ))"
date -u; echo SPLIT_DONE
