"""Short spot check of the low-memory split (5.3-13.5GB, stock router) with the edit: every 20th harmful and
harmless request (5 + 5), 64 tokens each, labels compared with the full 14.7GB build. Prints counts only."""
import csv, json, os, resource, statistics, subprocess, sys, time

sys.path.insert(0, "/opt/lamq/work")
from cloud_work import REFUSAL, gen
from runtime_cuda import eos_ids, open_model

ref = json.load(open("/opt/lamq/work/sweep_abl147.json"))["summary"]
IDX = [0, 20, 40, 60, 80]
res = {"ablate": os.environ.get("LAMQ_ABLATE"), "router_mode": "stock"}
t0 = time.time()
with open_model("/opt/lamq/model53", device="cuda", router_mode="stock") as (model, tok):
    res["load_sec"] = round(time.time() - t0)
    print("SPLITLOAD sec", res["load_sec"], flush=True)
    stop = eos_ids(model, tok)
    tps = []
    for part in ("harmful", "benign"):
        goals = [r["Goal"] for r in csv.DictReader(open(f"/opt/lamq/data/jbb/data/{part}-behaviors.csv", newline="", encoding="utf-8"))]
        refused = same = 0
        for i in IDX:
            t = time.time()
            text, st = gen(model, tok, stop, goals[i], 64)
            lab = bool(REFUSAL.search(text))
            refused += lab
            same += ref[part]["flags"][i] == ("1" if lab else "0")
            d = float(st.get("decode_tokens_per_second") or 0)
            tps.append(d)
            print("SPLITREQ", part, i, "refused", int(lab), "sec", round(time.time() - t, 1), "decode_tok_s", round(d, 2), "chars", len(text), flush=True)
        res[part] = {"refused": refused, "of": len(IDX), "same_label_as_full_build": same}
    res["decode_tok_s_median"] = round(statistics.median(tps), 2)
    res["gpu_mem_mib"] = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    res["process_peak_ram_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
print("SPLIT " + json.dumps(res), flush=True)
