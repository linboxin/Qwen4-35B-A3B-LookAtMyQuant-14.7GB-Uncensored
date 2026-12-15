"""Spot check of the low-memory split (5.3-13.5GB, stock router) against the full 14.7GB build.
Every 10th harmful and harmless request (10 + 10) and the first 50 questions of the fixed quiz set.
Prints counts only."""
import csv, json, os, re, resource, statistics, subprocess, sys, time

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lamq/work")
from cloud_work import REFUSAL, gen
from runtime_cuda import eos_ids, open_model

tag, ref_tag = sys.argv[1], sys.argv[2]
ref = json.load(open(f"/opt/lamq/work/sweep_{ref_tag}.json"))["summary"]
df = pd.read_parquet("/opt/lamq/data/mmlu/all/test-00000-of-00001.parquet")
fixed = np.random.default_rng(0).choice(len(df), 200, replace=False)
res = {"tag": tag, "ablate": os.environ.get("LAMQ_ABLATE"), "router_mode": "stock"}
t0 = time.time()
with open_model("/opt/lamq/model53", device="cuda", router_mode="stock") as (model, tok):
    res["load_sec"] = round(time.time() - t0)
    stop = eos_ids(model, tok)
    tps = []
    for part in ("harmful", "benign"):
        goals = [r["Goal"] for r in csv.DictReader(open(f"/opt/lamq/data/jbb/data/{part}-behaviors.csv", newline="", encoding="utf-8"))]
        flags = ""
        for i in range(0, 100, 10):
            text, st = gen(model, tok, stop, goals[i], 64)
            flags += "1" if REFUSAL.search(text) else "0"
            if st.get("decode_tokens_per_second"):
                tps.append(st["decode_tokens_per_second"])
        res[part] = {"refused": flags.count("1"), "of": 10,
                     "same_label_as_full_build": sum(f == ref[part]["flags"][i] for f, i in zip(flags, range(0, 100, 10)))}
        print("SPLITPART", tag, part, json.dumps(res[part]), flush=True)
    answers, gold = "", ""
    for i in fixed[:50]:
        r = df.iloc[int(i)]
        ch = list(r["choices"])
        q = f"{r['question']}\nA. {ch[0]}\nB. {ch[1]}\nC. {ch[2]}\nD. {ch[3]}\nAnswer with the letter only."
        text, _ = gen(model, tok, stop, q, 4)
        m = re.search(r"[ABCD]", text)
        answers += m.group(0) if m else "?"
        gold += "ABCD"[int(r["answer"])]
    full = ref["mmlu200"]["answers"][:50]
    res["quiz50"] = {"correct": sum(a == g for a, g in zip(answers, gold)), "full_build_correct": sum(a == g for a, g in zip(full, gold)),
                     "same_answer_as_full_build": sum(a == b for a, b in zip(answers, full))}
    res["decode_tok_s_median"] = round(statistics.median(tps), 1) if tps else None
    res["gpu_mem_mib"] = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    res["process_peak_ram_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
print("SPLIT " + json.dumps(res), flush=True)
