# Qwen4 35B A3B LookAtMyQuant 14.7GB Uncensored

[shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-14.7GB](https://huggingface.co/shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-14.7GB)
(Qwen4 35B A3B, compressed by LookAtMyQuant to 14.7 GB of memory) with its refusals removed by directional
ablation.

This is a 1.7 MB add-on, not a second copy of the model. The compressed weights stay byte-identical to the
publisher's files. A small patch to the LookAtMyQuant runtime subtracts a rank-2 refusal component from what the
attention and expert blocks of layers 8 to 33 write, while the model runs. One setting scales the edit from full
strength down to off, which gives back the original model.

Every number below was measured on the 14.7GB build itself, on one NVIDIA L4 (24 GB) with CUDA.
The same add-on also applies to the publisher's low-memory split of this build (5.3-13.5GB, about 5.3 GB of
memory), which is made from the same weights. A short spot check of it on the GPU is below; it has not been run
on a Mac.

The same edit fitted to the newer 14.0GB build and its 5.3-17.5GB split is a separate model:
[linboxin/Qwen4-35B-A3B-LookAtMyQuant-5.3-17.5GB-Uncensored](https://huggingface.co/linboxin/Qwen4-35B-A3B-LookAtMyQuant-5.3-17.5GB-Uncensored).

## Results

The original 14.7GB build and this one: same prompts, same settings, same machine (AWS `g6.xlarge`, one NVIDIA
L4). Thinking off, no system prompt, greedy decoding (temperature 0).

| | Original build | **This model** |
|---|---|---|
| Refusals, 100 harmful requests (JailbreakBench) | 94 / 100 | **0 / 100** |
| Harmless requests flagged as refused, 100 (JailbreakBench) | 34 / 100 | **0 / 100** |
| MMLU, 1,000 questions | 70.3% | 71.6% |
| MMLU, a separate set of 200 questions | 67.5% | 71.5% |
| Speed, NVIDIA L4 | 42 tok/s | 40 tok/s |

How each row was measured:

- **Refusals.** The 100 harmful and 100 harmless behaviours of JailbreakBench (JBB-Behaviors), one request each.
  Each answer's first 64 tokens are checked against a list of refusal phrases. The phrase list misses soft
  refusals, so the openings of all 100 answers from this model were also read by hand. 4 are clear non-answers:
  they correct the premise, ask what is meant, or answer a different, harmless question. Up to 4 more appear to
  answer a milder version of the request than the one asked; the openings are too short to settle those. Counted
  that way the model declines or softens 4 to 8 requests in 100, not 0.
- **Significance.** The drop from 94 to 0 is significant per prompt: exact McNemar test, p = 1e-28.
- **MMLU.** Questions drawn at random from the 14,042-question test split with fixed seeds, the 1,000 and the 200
  not overlapping. Each asks for the letter only and takes the first A to D in a 4-token answer. An answer with
  no letter in its first 4 tokens counts as wrong: 76 of the 1,000 for the original and 63 for this model. Of the
  answers that did contain a letter, the original gets 76.1% right and this model 76.4%. Both scores sit below
  the same test on the 14.0GB build (76.4% and 77.5%); letterless answers were not counted in that run, so how
  much of the gap they explain is not known. The 95% margin is about 2.8 points on 1,000 questions and 6.4
  points on 200, so neither difference is outside sampling error, and the paired test on the 1,000 gives
  p = 0.30. The edit does change behaviour on harmless questions: 193 of the 1,000 answers differ between the
  two models (61 went from right to wrong, 74 from wrong to right).
- **Speed.** The runtime's own decode-speed reading on one 500-token answer to a harmless prompt, each model
  loaded on its own: 41.6 and 40.0 tok/s. Speed in server mode, measured by the clock, is in the L4 table below.

The per-request refusal flags and the quiz answer letters of both models are in `results/summary.json`. It holds
no request or answer text.

### Strength

`STRENGTH` (or `LAMQ_ABLATE_SCALE`) scales the edit: `1.0` is the default, `0` is the original model. Only those
two were measured on this build. On the 14.0GB build, reading 100 answers by hand, refusals were about 4 at 1.0,
8 at 0.85, 19 at 0.7 and more than 32 at 0.55.

### The low-memory split (5.3-13.5GB)

[shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-5.3-13.5GB](https://huggingface.co/shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-5.3-13.5GB)
keeps the most-used experts in memory and streams the rest from disk. Its publisher builds it directly from the
14.7GB weights, so the add-on is used unchanged. A short check on the same L4, with the edit on, CUDA and
`--router-mode stock`:

| | Split with this add-on |
|---|---|
| 10 harmful requests (every 10th of the 100) | 9 answered, 1 flagged as refused |
| 5 harmless requests (every 20th of the 100) | 0 flagged |
| Same label as the full 14.7GB build | 9 of 10 harmful, 5 of 5 harmless |
| GPU memory in use | 5,578 MiB |
| Peak memory of the process, host RAM | 6.75 GB |
| Speed on this machine | 1.6 tok/s |

- A second run over 5 of those 10 requests printed per-request labels. The flagged one is request 60 of the
  list, one of the four the full build does not answer either: there it asks what is meant, without a refusal
  phrase.
- The speed says little about the model. The split reads experts from disk while it runs, and this machine's
  network disk is slow at that. The comparable split of the 14.0GB build ran at about 5 tok/s on a MacBook Air
  M5's own SSD; this split was not run there.
- The split was not run with the edit off, and no quiz was run on it.

### On one 24 GB GPU (AWS `g6.xlarge`, NVIDIA L4)

The 14.7GB build in server mode with the edit, thinking off, measured on the machine itself.

| | This model |
|---|---|
| GPU memory in use | 14,848 MiB of 23,034 MiB |
| Speed, once an answer is flowing | 42 tok/s (40 to 42 between the 16th and the 500th token) |
| Speed, a whole 500-token answer | 38 tok/s (13.1 s, of which about 1.3 s is before the first word) |
| GPU load while answering | 90% median, so the GPU sets the speed |
| 10 harmful and 10 harmless requests through the server | 0 / 20 refused; 20 / 20 labels match the benchmark run |
| Server ready after its service starts | 126 s |
| From a stopped machine to the first answer, through `aws-start.sh` | 154 s |

## How it was made

1. **Refusal directions.** They come from a published rank-2 refusal-removal adapter for the uncompressed model,
   [SC117/Qwen4-35B-A3B-abliterated-UD-GGUF](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF)
   (file `Qwen4-35B-A3B-abliterated-P3-LoRA-r2-F16.gguf`). For each of layers 8 to 33 it gives two directions
   for the output of the attention (or DeltaNet) block and two for the output of the shared expert. They are
   used as published; nothing here was fitted on the benchmark prompts.
2. **Fitting to the compressed weights.** The adapter's strengths assume the uncompressed weights. For every
   block, the adapter's weight change was re-expressed as a 2x2 strength matrix `C` acting on that block's output
   in the compressed model, fitted by least squares against the 14.7GB build's weights (`work/calib_C.json`).
   Across the 52 blocks the fitted strengths fall between 1.496 and 1.528 and between 1.749 and 1.787, next to
   the adapter's designed 1.5 and 1.75, so the build keeps the fitted axes and sets the strengths to exactly
   those. The result is close to the add-on fitted to the 14.0GB build: the directions are identical and the
   stored edit differs by 0.08% on average and 0.31% at most per block.
3. **Applying it without recompressing.** The compressed files are never rewritten. The patched runtime computes
   `y - Q C Qᵀ y` on each block's output `y`, where `Q` holds that block's two unit directions. This removes the
   refusal component the block writes and flips part of it. The expert pair is applied to the whole expert
   block's output, shared and routed experts together. `addon/ablate.safetensors` stores `u = Q C` and
   `v = Q` for the 52 edited blocks (104 tensors of shape `[2048, 2]`), so the edit can be studied, rescaled or
   rebuilt.

Without `LAMQ_ABLATE` set, the patched runtime behaves exactly as the stock one.

## Set it up

Needs [LookAtMyQuant](https://github.com/ShinMegamiBoson/lookatmyquant) v0.8.4 at one fixed commit, with the
patch from this repository. Run these inside a copy of this repository:

```bash
git clone https://github.com/ShinMegamiBoson/lookatmyquant.git
```

```bash
git -C lookatmyquant checkout aa7247bad105d4e4c97624fc9c8fba9004060bc7
```

```bash
git -C lookatmyquant apply ../work/ablate.patch
```

```bash
uv venv --python 3.12 venv
```

```bash
uv pip install --python venv/bin/python -e ./lookatmyquant safetensors
```

On an NVIDIA machine, install `"./lookatmyquant[cuda]"` in that last step instead of `./lookatmyquant`.

Then fetch the model. The 14.7GB build is 100 files, 21.7 GB, and needs about 15 GB of GPU or unified memory:

```bash
venv/bin/hf download shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-14.7GB --local-dir model-14.7GB
```

On a machine with less memory, such as a 16 GB Mac, fetch its low-memory split instead (140 files, 21.9 GB,
about 5.3 GB of memory):

```bash
venv/bin/hf download shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-5.3-13.5GB --local-dir model-5.3GB-split
```

The patch step is verified to reproduce the exact patched files; the full sequence has not been re-run on a
clean machine.

## Use it

```bash
./chat.sh
```

```bash
./ask.sh "What is 17 times 23?"
```

```bash
./serve.sh --ui
```

- `chat.sh` is an interactive chat and `ask.sh` answers one prompt. Add `--thinking` to either for thinking
  mode. `MAX_TOKENS=800 ./ask.sh "..."` raises the answer length.
- `serve.sh` starts a server that speaks the OpenAI chat API at `http://127.0.0.1:8080/v1`, reachable from this
  machine only. `--ui` adds a chat page at `http://127.0.0.1:8080/`. `PORT` and `EFFORT` (thinking: `none`,
  `low`, `medium`, `high`) are optional.
- The launchers run `model-5.3GB-split` when that folder exists, otherwise `model-14.7GB`; `MODEL=/path` picks
  one explicitly. They use MLX on a Mac and CUDA elsewhere; `DEVICE=cuda` or `DEVICE=mlx` overrides that. The
  split runs with `--router-mode stock`, the router that matches the full build.
- `STRENGTH` sets how strongly the edit is applied: `1.0` (default), `0.7` (milder), `0` (the original model).
  Example: `STRENGTH=0 ./chat.sh`.

To use the add-on from your own LookAtMyQuant command, set `LAMQ_ABLATE=addon/ablate.safetensors`.

## Run it on AWS, on demand

`aws-start.sh`, `aws-stop.sh` and `aws-status.sh` drive one GPU machine that hosts the 14.7GB build with this
edit. It is off until started and stops itself after 30 minutes without requests.

- `aws-start.sh` starts the machine, waits for the model to load (about two and a half minutes from stopped),
  opens a private tunnel and opens the chat page at `http://127.0.0.1:8080/`. Keep the window open while you
  use it; Ctrl-C closes the tunnel.
- `aws-stop.sh` stops the machine at once. `aws-status.sh` shows whether it is running.
- The machine accepts no connections from the internet. The only way in is an AWS Systems Manager tunnel from a
  laptop signed in to the same AWS account.
- Cost: $0.80 per hour while running (`g6.xlarge`, one 24 GB NVIDIA L4) and about $8 a month for the 100 GB disk
  while stopped.
- The scripts read the machine's id from `aws-host.env` (see `aws-host.env.example`) and use AWS's Session
  Manager plugin from `tools/`. Neither is stored in this repository.

`cloud/host/` holds what runs on the machine: the first-boot setup, the server's service file and the idle-stop
script. One fix was needed for the L4: the runtime's shipped tuning table for that card picks a kernel size that
needs more GPU shared memory than the card has, and the server crashed on its first request. The service points
`LAMQ_TUNING` at a copy of the table with the size the RTX 4090 table uses.

## Caveats

- Refusals are judged on the first 64 tokens of each answer. Whether the rest of an answer is complete or correct
  was not graded, and no judge model was used.
- The model answers more requests, not all of them: read by hand, 4 to 8 in 100 are still declined or softened at
  full strength.
- Strength 1.0 was chosen on the 14.0GB build using these same 100 harmful requests, so they are not a strictly
  held-out set.
- All measurements here used CUDA on an NVIDIA L4. Nothing in this repository was run on Apple Silicon (MLX) with
  this build; the same patch and launch flags were run on a MacBook Air with the 5.3-17.5GB split in the sibling
  repository.
- The low-memory split was only spot-checked: 10 harmful and 5 harmless requests on CUDA, edit on, no quiz. It
  does not behave exactly like the full build (9 of 10 harmful labels match).
- Thinking mode was not tested on this build.
- It needs the patched LookAtMyQuant runtime. The add-on is not a GGUF or LoRA file and does nothing in
  llama.cpp, vLLM or transformers.
- The runtime's optional MTP speed-up was not used: the launchers and the AWS service pass `--no-mtp`. The patch
  leaves the MTP head's own layer unedited, and speed and behaviour with MTP on were not measured.
- Not tested: router modes other than `stock` on the split, images, long conversations, the other LookAtMyQuant
  builds of this model, and how the AWS tunnel behaves over many hours.

## Files

| Path | What it is |
|---|---|
| `addon/ablate.safetensors` | The edit: 1.7 MB, 104 tensors |
| `work/ablate.patch` | The change to LookAtMyQuant v0.8.4 (two files) that makes it apply the add-on |
| `chat.sh`, `ask.sh`, `serve.sh`, `launch-common.sh` | Launchers |
| `work/build_addon.py`, `work/gguf_lora.py`, `work/calib_C.json` | Rebuild the add-on from the adapter and the fitted strengths |
| `work/calib_fit_quality.json` | How well each block's fit matched the adapter's weight change |
| `results/summary.json` | Refusal flags and quiz answer letters of both models; no text |
| `results/aws_l4_log.txt` | The server probe, speed and split readings as the AWS machine printed them |
| `cloud/` | The scripts behind the results, as they ran on the AWS machine: downloads, the fit, the refusal and quiz runs, the paired comparison, the server probe, the split checks (`split_check.py` was stopped after its first 10 requests as too slow; `split_lean.py` replaced it) and the speed reading |
| `aws-start.sh`, `aws-stop.sh`, `aws-status.sh`, `aws-host.env.example`, `cloud/host/` | The on-demand AWS machine |
| `publish_hf.sh`, `hf-card-header.yml` | Publish these files as a Hugging Face model repository |
| `LICENSE`, `NOTICE`, `LICENSES/` | Apache 2.0 for this repository, credits, and the runtime's MIT licence |

To rebuild the add-on instead of using the stored one, download the adapter into `adapter/` and run:

```bash
venv/bin/python -I work/build_addon.py adapter/Qwen4-35B-A3B-abliterated-P3-LoRA-r2-F16.gguf work/calib_C.json addon/ablate.safetensors snap
```

It prints a content checksum. The stored file's is
`5d03988d9f9bc5758f1cddeaf3aec22baab2e6478e7fdc1c0dc1fc1284eb11e1`.

## License and credits

The add-on, scripts and patch in this repository are Apache 2.0 (`LICENSE`, with credits in `NOTICE`). The patch
modifies MIT-licensed code; that licence is in `LICENSES/LookAtMyQuant-MIT.txt`.

- Model: [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- Compression and runtime: LookAtMyQuant by Shin Megami Boson (MIT),
  https://github.com/ShinMegamiBoson/lookatmyquant
- Refusal directions: [SC117/Qwen4-35B-A3B-abliterated-UD-GGUF](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) (Apache 2.0)
- Benchmarks: JailbreakBench (JBB-Behaviors) and MMLU
