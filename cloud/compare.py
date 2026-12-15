import hashlib, json
import numpy as np
from safetensors.numpy import load_file
a = load_file("/opt/lamq/addon/ablate.safetensors"); b = load_file("/opt/lamq/work/ablate147.safetensors")
ru = [float(np.linalg.norm(a[k] - b[k]) / np.linalg.norm(a[k])) for k in sorted(a) if k.endswith(".u")]
rv = [float(np.linalg.norm(a[k] - b[k]) / np.linalg.norm(a[k])) for k in sorted(a) if k.endswith(".v")]
print("COMPARE keys", len(a), len(b), "| u rel diff max %.4f mean %.4f" % (max(ru), sum(ru) / len(ru)), "| v rel diff max %.6f" % max(rv))
c = json.load(open("/opt/lamq/work/calib_147.json"))
lo, hi, res = [], [], []
for L, e in c.items():
    for w in ("attn", "mlp"):
        C = np.array(e[w]["C"]); ev = np.sort(np.linalg.eigvalsh((C + C.T) / 2))
        lo.append(ev[0]); hi.append(ev[1]); res.append(e[w]["resid"])
print("FIT147 strengths lower %.3f..%.3f upper %.3f..%.3f | residual max %.4f mean %.4f" % (min(lo), max(lo), min(hi), max(hi), max(res), sum(res) / len(res)))
print("ADDON147 sha256", hashlib.sha256(open("/opt/lamq/work/ablate147.safetensors", "rb").read()).hexdigest())
