#!/bin/bash
# The speed reading (original, then edited), then the model server is started again.
# A stage that did not concern the 14.7GB build ran between the two and is left out here.
exec > /opt/lamq/work/tail147.log 2>&1
export HOME=/root PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 LAMQ_TUNING=/opt/lamq/work/l4_tuning.json LAMQ_MODEL=/opt/lamq/model147
export PATH=/opt/lamq/venv/bin:/usr/local/cuda/bin:$PATH
cd /opt/lamq/work
systemctl stop lamq-serve; sleep 4
unset LAMQ_ABLATE LAMQ_ABLATE_SCALE
date -u; echo STAGE speed
/opt/lamq/venv/bin/python speed_pair.py original > speed_base.log 2>&1; echo "SPEED_BASE_EXIT $?"; grep "^SPEED" speed_base.log
LAMQ_ABLATE=/opt/lamq/addon147/ablate.safetensors LAMQ_ABLATE_SCALE=1.0 /opt/lamq/venv/bin/python speed_pair.py edited > speed_edit.log 2>&1; echo "SPEED_EDIT_EXIT $?"; grep "^SPEED" speed_edit.log
date -u; echo STAGE restart
T0=$(date +%s); systemctl start lamq-serve
until curl -sf -o /dev/null --max-time 3 http://127.0.0.1:8080/v1/models; do
  sleep 2
  if [ $(( $(date +%s) - T0 )) -gt 600 ]; then echo RESTART_TIMEOUT; break; fi
done
echo "RESTART_READY_SEC $(( $(date +%s) - T0 ))"
date -u; echo TAIL_DONE
