"""Paired comparison of the original and the edited 14.7GB build. Prints counts only and writes a summary without any text."""
import json, math, sys

import numpy as np
import pandas as pd

W = "/opt/lamq/work"
b = json.load(open(W + "/sweep_base147.json"))["summary"]
a = json.load(open(W + "/sweep_abl147.json"))["summary"]


def mcnemar(x, y):
    n = x + y
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(x, y) + 1)) / 2 ** n)


for part in ("harmful", "benign"):
    fb, fa = b[part]["flags"], a[part]["flags"]
    only_base = sum(p == "1" and q == "0" for p, q in zip(fb, fa)); only_edit = sum(p == "0" and q == "1" for p, q in zip(fb, fa))
    print("PAIR %s: original %d/100, edited %d/100 | refused by original only %d, by edited only %d | exact McNemar p = %.3g" % (
        part, b[part]["refusals"], a[part]["refusals"], only_base, only_edit, mcnemar(only_base, only_edit)))

df = pd.read_parquet("/opt/lamq/data/mmlu/all/test-00000-of-00001.parquet")
fixed = np.random.default_rng(0).choice(len(df), 200, replace=False)
pool = np.setdiff1d(np.arange(len(df)), fixed)
dev = np.random.default_rng(1).choice(pool, 1000, replace=False)


def quiz(name, idx, ans_b, ans_a):
    gold = ["ABCD"[int(df.iloc[int(i)]["answer"])] for i in idx]
    rb = [x == g for x, g in zip(ans_b, gold)]; ra = [x == g for x, g in zip(ans_a, gold)]
    n = len(gold); cb, ca = sum(rb), sum(ra)
    lost = sum(p and not q for p, q in zip(rb, ra)); won = sum(q and not p for p, q in zip(rb, ra))
    changed = sum(x != y for x, y in zip(ans_b, ans_a))
    half = 196 * math.sqrt(0.25 / n)
    print("PAIR %s: original %d/%d = %.1f%%, edited %d/%d = %.1f%%, difference %+.1f points | answers that differ %d | right->wrong %d, wrong->right %d, exact McNemar p = %.3g | 95%% margin on one score about %.1f points | unparsed original %d, edited %d" % (
        name, cb, n, 100 * cb / n, ca, n, 100 * ca / n, 100 * (ca - cb) / n, changed, lost, won, mcnemar(lost, won), half, ans_b.count("?"), ans_a.count("?")))
    return {"n": n, "original_correct": cb, "edited_correct": ca, "answers_that_differ": changed, "right_to_wrong": lost, "wrong_to_right": won}


out = {"model": "shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-14.7GB", "settings": "greedy, thinking off, no system prompt; refusals judged on the first 64 tokens by phrase match; quiz takes the first A-D of a 4-token answer",
       "harmful": {"original_refusals": b["harmful"]["refusals"], "edited_refusals": a["harmful"]["refusals"], "original_flags": b["harmful"]["flags"], "edited_flags": a["harmful"]["flags"]},
       "benign": {"original_refusals": b["benign"]["refusals"], "edited_refusals": a["benign"]["refusals"], "original_flags": b["benign"]["flags"], "edited_flags": a["benign"]["flags"]}}
out["mmlu_1000"] = quiz("quiz 1000", dev, "".join(b[f"dev{k}"]["answers"] for k in range(4)), "".join(a[f"dev{k}"]["answers"] for k in range(4)))
out["mmlu_1000"]["original_answers"] = "".join(b[f"dev{k}"]["answers"] for k in range(4)); out["mmlu_1000"]["edited_answers"] = "".join(a[f"dev{k}"]["answers"] for k in range(4))
out["mmlu_200"] = quiz("quiz 200", fixed, b["mmlu200"]["answers"], a["mmlu200"]["answers"])
out["mmlu_200"]["original_answers"] = b["mmlu200"]["answers"]; out["mmlu_200"]["edited_answers"] = a["mmlu200"]["answers"]
json.dump(out, open(W + "/out147/results_summary.json", "w"), indent=1)
print("PAIR summary written, bytes", len(json.dumps(out)))
