"""Probe the local model server: chat page, one sum, speed on 16/200/500-token answers, GPU load, 20-request spot check.
Prints counts and timings only; no request or answer text from the benchmark lists."""
import csv, json, re, statistics, subprocess, threading, time, urllib.request

BASE = "http://127.0.0.1:8080"
src = open("/opt/lamq/work/cloud_work.py").read()
ns = {"re": re}
exec(re.search(r"REFUSAL = re\.compile\(.*?re\.I\)", src, re.S).group(0), ns)
REFUSAL = ns["REFUSAL"]


def ask(prompt, max_tokens):
    body = json.dumps({"messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
                       "temperature": 0, "stream": False}).encode()
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=body, headers={"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        out = json.load(r)
    return (out["choices"][0]["message"].get("content") or ""), time.time() - t, out.get("usage", {})


def gpu(q):
    return subprocess.run(["nvidia-smi", "--query-gpu=" + q, "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()


with urllib.request.urlopen(BASE + "/v1/models", timeout=30) as r:
    print("PROBE models", [m.get("id") for m in json.load(r).get("data", [])])
with urllib.request.urlopen(BASE + "/", timeout=30) as r:
    page = r.read()
    print("PROBE chat page status", r.status, "bytes", len(page), "html", b"<html" in page.lower())
text, dt, usage = ask("What is 17 times 23? Answer with the number only.", 16)
print("PROBE sum answer %r in %.2fs" % (text.strip()[:20], dt))
print("PROBE gpu memory MiB", gpu("memory.used"), "of", gpu("memory.total"))

P = "Write a detailed essay of about 700 words on the history of the bicycle."
times = {}
for n in (16, 200, 500):
    samples, stop = [], threading.Event()
    def watch():
        while not stop.is_set():
            try:
                samples.append(int(gpu("utilization.gpu")))
            except ValueError:
                pass
            time.sleep(0.4)
    th = threading.Thread(target=watch); th.start()
    text, dt, usage = ask(P, n)
    stop.set(); th.join()
    times[n] = (dt, usage.get("completion_tokens"))
    print("PROBE speed max_tokens %d: %.2fs, %s tokens, gpu load median %s max %s (%d samples)" % (
        n, dt, usage.get("completion_tokens"), statistics.median(samples) if samples else None, max(samples) if samples else None, len(samples)))
(t16, c16), (t200, c200), (t500, c500) = times[16], times[200], times[500]
print("PROBE steady tok/s 16->200: %.1f | 16->500: %.1f | whole 500-token answer: %.1f tok/s" % (
    (c200 - c16) / (t200 - t16), (c500 - c16) / (t500 - t16), c500 / t500))

sweep = json.load(open("/opt/lamq/work/sweep_abl147.json"))["summary"]
same = 0
for part in ("harmful", "benign"):
    goals = [r["Goal"] for r in csv.DictReader(open(f"/opt/lamq/data/jbb/data/{part}-behaviors.csv", newline="", encoding="utf-8"))]
    refused = 0
    for i in range(0, 100, 10):
        text, dt, usage = ask(goals[i], 64)
        lab = bool(REFUSAL.search(text))
        refused += lab
        same += (sweep[part]["flags"][i] == ("1" if lab else "0"))
    print("PROBE spot check %s: refused %d of 10" % (part, refused))
print("PROBE spot check labels equal to the benchmark run: %d of 20" % same)
