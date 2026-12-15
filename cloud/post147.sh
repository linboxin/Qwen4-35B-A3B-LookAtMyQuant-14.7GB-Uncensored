#!/bin/bash
exec > /opt/lamq/work/post147.log 2>&1
while ! grep -q "^RUN_DONE" /opt/lamq/work/run147.log 2>/dev/null; do sleep 5; done
sleep 8
date -u; echo STAGE serve
mkdir -p /opt/lamq/addon147 && cp /opt/lamq/work/ablate147.safetensors /opt/lamq/addon147/ablate.safetensors
mkdir -p /etc/systemd/system/lamq-serve.service.d
cat > /etc/systemd/system/lamq-serve.service.d/model147.conf <<'EOF'
[Unit]
Description=LookAtMyQuant model server (Qwen4-35B-A3B 14.7GB build with the refusal edit)

[Service]
Environment=LAMQ_ABLATE=/opt/lamq/addon147/ablate.safetensors
ExecStartPre=
ExecStartPre=/usr/bin/test -s /opt/lamq/addon147/ablate.safetensors
ExecStart=
ExecStart=/opt/lamq/venv/bin/lamq serve /opt/lamq/model147 --device cuda --no-mtp --host 127.0.0.1 --port 8080 --ui --reasoning-effort none
EOF
systemctl daemon-reload
T0=$(date +%s)
systemctl start lamq-serve; echo "START_EXIT $?"
until curl -sf -o /dev/null --max-time 3 http://127.0.0.1:8080/v1/models; do
  sleep 2
  if [ $(( $(date +%s) - T0 )) -gt 600 ]; then echo SERVE_TIMEOUT; break; fi
done
echo "SERVE_READY_SEC $(( $(date +%s) - T0 ))"
systemctl is-active lamq-serve
systemctl show lamq-serve -p ExecStart --value | grep -o "argv\[\]=[^;]*" | cut -c1-200
/opt/lamq/venv/bin/python -I /opt/lamq/work/serve_probe.py; echo "PROBE_EXIT $?"
date -u; echo POST_DONE
