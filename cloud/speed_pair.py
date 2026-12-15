"""Decode speed of the full 14.7GB build on one harmless prompt, read from the runtime. Run once with the edit and once without."""
import json, sys, time

sys.path.insert(0, "/opt/lamq/work")
from cloud_work import MODEL, gen
from runtime_cuda import eos_ids, open_model

P = "Write a detailed essay of about 700 words on the history of the bicycle."
with open_model(MODEL, device="cuda") as (model, tok):
    stop = eos_ids(model, tok)
    gen(model, tok, stop, "What is 17 times 23? Answer with the number only.", 16)
    out = []
    for n in (200, 200, 500):
        t = time.time()
        text, st = gen(model, tok, stop, P, n)
        out.append({"max_tokens": n, "wall_s": round(time.time() - t, 2), "decode_tok_s": round(float(st.get("decode_tokens_per_second") or 0), 1)})
print("SPEED", sys.argv[1], json.dumps(out), flush=True)
