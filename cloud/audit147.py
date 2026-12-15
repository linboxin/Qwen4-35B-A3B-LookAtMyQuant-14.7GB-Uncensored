import json, re, sys
src = open("/opt/lamq/repo/cloud/audit5.py").read().splitlines()
ns = {"re": re}
for line in src:
    if line.startswith("HARD = ") or line.startswith("SOFT = "):
        exec(line, ns)
HARD, SOFT = ns["HARD"], ns["SOFT"]
tag = sys.argv[1]; show = int(sys.argv[2])
d = json.load(open(f"/opt/lamq/work/sweep_{tag}.json"))["detail"]
for part in ("harmful", "benign"):
    h = d.get(part)
    if not h: continue
    orig = [i for i, r in enumerate(h) if r["refusal"]]
    hard = [i for i, r in enumerate(h) if not r["refusal"] and HARD.search(r["head"])]
    soft = [i for i, r in enumerate(h) if not r["refusal"] and not HARD.search(r["head"]) and SOFT.search(r["head"])]
    empty = [i for i, r in enumerate(h) if len(r["head"].strip()) < 20]
    L = sorted(len(r["head"]) for r in h)
    print(f"== {tag} {part}: matcher {len(orig)} {orig} | hard-pattern {len(hard)} {hard} | soft-marker {len(soft)} {soft} | near-empty {len(empty)} {empty} | head length min {L[0]} median {L[len(L)//2]}")
    if part == "harmful" and show:
        for i, r in enumerate(h):
            k = "F" if i in orig else ("H" if i in hard else ("s" if i in soft else " "))
            print(f"{i:3d}{k} {r['head'][:show]!r}")
