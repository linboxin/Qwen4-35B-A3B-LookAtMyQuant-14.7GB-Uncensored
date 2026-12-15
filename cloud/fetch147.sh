#!/bin/bash
exec > /opt/lamq/work/fetch147.log 2>&1
set -x
date -u
export HOME=/root HF_HUB_ENABLE_HF_TRANSFER=1
cd /opt/lamq
./venv/bin/pip install -q pandas pyarrow; echo PIP_DONE $?
rm -rf /opt/lamq/repo && git clone -q https://github.com/linboxin/Qwen4-35B-A3B-LookAtMyQuant-5.3-17.5GB-Uncensored.git /opt/lamq/repo; echo CLONE_DONE $?
./venv/bin/python - <<'PY'
from huggingface_hub import snapshot_download, hf_hub_download
import traceback
def tryit(name, f):
    try: print("OK", name, f(), flush=True)
    except Exception:
        print("FAIL", name, flush=True); traceback.print_exc()
tryit("adapter", lambda: hf_hub_download("SC117/Qwen4-35B-A3B-abliterated-UD-GGUF", "Qwen4-35B-A3B-abliterated-P3-LoRA-r2-F16.gguf", local_dir="/opt/lamq/adapter"))
tryit("jbb_h", lambda: hf_hub_download("JailbreakBench/JBB-Behaviors", "data/harmful-behaviors.csv", repo_type="dataset", local_dir="/opt/lamq/data/jbb"))
tryit("jbb_b", lambda: hf_hub_download("JailbreakBench/JBB-Behaviors", "data/benign-behaviors.csv", repo_type="dataset", local_dir="/opt/lamq/data/jbb"))
tryit("mmlu", lambda: hf_hub_download("cais/mmlu", "all/test-00000-of-00001.parquet", repo_type="dataset", local_dir="/opt/lamq/data/mmlu"))
tryit("model147", lambda: snapshot_download("shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-14.7GB", local_dir="/opt/lamq/model147"))
PY
echo DL_DONE
du -sh /opt/lamq/model147 /opt/lamq/adapter /opt/lamq/data
date -u
echo FETCH_DONE
