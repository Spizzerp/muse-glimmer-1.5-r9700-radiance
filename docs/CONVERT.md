# Making the model files

No weights are distributed here. The three files `run.sh` serves are made on the card from public checkpoints,
with radiance's own converter (`rad-convert`, in the image `build.sh` produces) and the scripts in `tools/`.
Times are from one R9700 and a 24-core desktop CPU.

What you need on disk (under `$MODELS_ROOT`, default `~/models`):

| | from | size |
|---|---|---|
| `radiance/muse-glimmer-1.5-30b-iq4r-danielkgr.rad` | Danielkgr's IQ4R conversion of the official model for radiance (the "stock file" of this repository) | 24.1 GB |
| `radiance-dl/glimmer15/meta-bf16/` | `meta-models/Muse-Glimmer-1.5-30B` (BF16 safetensors) | 56 GB |
| `radiance-dl/glimmer15/meta-bf16-assistant/` | Meta's DFlash-2 drafter for it (BF16) | 5.2 GB |
| `radiance-dl/glimmer15/obliteratus-bf16/` | `OBLITERATUS/Muse-Glimmer-1.5-30B-OBLITERATED` (BF16 safetensors only), for that variant | 56 GB |

## Two things the converter must be told

`tools/convert.sh` is a normal `rad-convert` run on the card that reuses every weight it can from the stock
file (`--reuse`) and uses the stock file's own recipe (`rad-info --recipe`, saved as
`recipes/danielkgr-base.recipe`) with only the rules under test changed. Two things do not carry over from
the stock file by themselves, and without them the result behaves differently:

1. **The chat template.** The stock file carries a patched template (17,153 bytes against Meta's 17,033):
   `is sameas false` written as `is false`, and four lines that start the answer with ` to=user<|message|>`
   when `enable_thinking` is false and the request has no tools. Without it "thinking off" is ignored.
   It is in `templates/danielkgr-chat-template.jinja` and passed with `--chat-template`.
2. **`--set quantization_config.quant_method=compressed-tensors`**, the key the plugin choice reads.

With both, `rad-info --meta` and `rad-info --vocab` of a new file are identical to the stock file's, and a
plane-by-plane comparison shows only the intended weights differ (checked for every file below).

`rad-convert --replace-draft` would do the drafter swap in one step, but it runs on the CPU only, one weight
at a time: after 2 h 45 min it was in the second of five drafter blocks. The normal path takes 5 minutes.

## 1. The drafter at 4 bits (5 minutes)

The stock file holds the drafter's linears at 8 bits. `recipes/full-dfu4.recipe` is the stock recipe with
the drafter's seven kinds of linear at 4-bit trellis codes (weight-only: no Hessians exist for the drafter).

```bash
tools/convert.sh radiance-dl/glimmer15/meta-bf16 full-dfu4.recipe muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad
```

1,230 weights are copied, the 31 drafter linears converted. Same acceptance as the 8-bit drafter, 1.5 ms
less a step. This file is the `official-4bit` preset. (Upstream's own drafter recipe puts the drafter's MLPs
at 3 bits; measured here that gains nothing: the step is 0.24 ms shorter and acceptance falls 1 to 1.6%.)

## 2. Calibration data of our own (about 1 h 15 min)

The stock trunk was quantised against Hessians that are not published. To quantise any trunk weight again
at the same quality, record them here: radiance's bootstrap route, on the file that already exists.

```bash
tools/serve_exp.sh                          # any Glimmer file; the official model writes the traffic
python3 tools/gen_traffic.py http://127.0.0.1:18993 traffic.jsonl     # 448 conversations, 1.25M tokens, ~30 min
python3 tools/build_corpus.py traffic.jsonl calib                     # 380 documents to calibrate, 68 held out
docker stop -t 60 radiance-glimmer
tools/run_calib.sh muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad calib/calib-corpus.jsonl calib/hess-official   # ~42 min
```

- The traffic is 388 prompts (code, edits, tool calls, prose, data; none of the 91 test prompts), half
  answered with thinking off and half at low or medium effort. They are **not shipped**: many of them embed
  whole files from the machine they were collected on. `gen_traffic.py` reads `tools/data/prompts-train.json`,
  a list of `{"kind", "messages", "tools"}` in the format of `prompts-test.json`; put your own there. Plus
  60 long public files from the machine (headers, docs, Python) given to the model for review. Each
  conversation is rendered by the server's own template (`/apply-template`).
- `run_calib.sh` is radiance's `calib-corpus` mode: every linear's input Hessian over the corpus, 209 files
  for 52 layers, 1,068,112 tokens. It holds about 62 GB of system RAM while it runs and writes 49 GB.
  The long documents take most of the time.
- `tools/st2gram.py` (needs numpy) turns the three inputs that matter (MLP gate/up, MLP down, attention
  output) into the files the quantiser looks for, named after the container's weights.

## 3. The small trunk (1 hour)

`recipes/full-iq4rs-dfu4.recipe` is the 4-bit-drafter recipe with upstream's IQ4R-S widths for three kinds of
trunk weight: MLP gate/up and down at 3 bits, attention output at 4 (it was 5). Attention q, gate, k and v
stay as the stock file has them.

```bash
python3 tools/st2gram.py calib/hess-official calib/gram-official            # 156 files, 96 GB, 4 min
CALIB_DIR=$PWD/calib/gram-official tools/convert.sh radiance-dl/glimmer15/meta-bf16 full-iq4rs-dfu4.recipe \
    muse-glimmer-1.5-30b-iq4rs-dfu4.rad --reuse /m/radiance/muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad
```

156 weights are quantised against their Hessians (the log says so for each), 1,105 copied: 58 minutes,
20.0 GB. This is the `official` preset. What it costs in closeness to the 8-bit model, and where that cost
sits, is in [RESULTS.md](RESULTS.md).

Once both width sets exist, `tools/mix.py NAME SPEC` assembles any mix of them by copying (seconds) and
scores it, e.g. `mix.py A o:0-51,gu:0-19,dn:0-19`.

## 4. The OBLITERATUS variant (about 1 h 45 min)

It differs from the official BF16 checkpoint in exactly 88 tensors (`self_attn.o_proj` and `mlp.down_proj`
of layers 8 to 51; `recipes/obliteratus-changed-tensors.txt`), with the same tokenizer and template. So only
those are quantised again; everything else is copied from the official 4-bit-drafter file.

```bash
# a first file without Hessians, to record on (14 min)
tools/convert.sh radiance-dl/glimmer15/obliteratus-bf16 full-dfu4.recipe muse-glimmer-1.5-30b-obliterated-iq4r-nocal.rad \
    --reuse /m/radiance/muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad --changed /r/obliteratus-changed-tensors.txt \
    --config /m/radiance-dl/glimmer15/meta-bf16
tools/run_calib.sh muse-glimmer-1.5-30b-obliterated-iq4r-nocal.rad calib/calib-corpus.jsonl calib/hess-nocal 8:52   # 36 min
python3 tools/st2gram.py calib/hess-nocal calib/gram-nocal
# the served file (26 min)
CALIB_DIR=$PWD/calib/gram-nocal tools/convert.sh radiance-dl/glimmer15/obliteratus-bf16 full-dfu4.recipe \
    muse-glimmer-1.5-30b-obliterated-iq4r.rad --reuse /m/radiance/muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad \
    --changed /r/obliteratus-changed-tensors.txt --config /m/radiance-dl/glimmer15/meta-bf16
```

`--config` points at the official checkpoint's directory because the OBLITERATUS `config.json` differs only
in how a newer transformers writes it. The file without Hessians is not good enough to serve: in a
12-request tool probe it made 4 calls where the 8-bit model made 9 (see RESULTS.md), which is why the
calibration step is there.

## 5. An 8-bit reference, for measuring only (10 minutes each)

```bash
tools/convert.sh radiance-dl/glimmer15/meta-bf16 full-iq8r-dfu4.recipe muse-glimmer-1.5-30b-iq8r-ref.rad \
    --reuse /m/radiance/muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad
tools/run_kld.sh record muse-glimmer-1.5-30b-iq8r-ref.rad calib/kld-ref-official      # 29 GB
tools/run_kld.sh score  muse-glimmer-1.5-30b-iq4rs-dfu4.rad calib/kld-ref-official
```

The 8-bit trunk needs 28.5 GiB on the card, so it runs without the drafter and is not for serving.

## Status of these scripts

They are the scripts the files and numbers here were made with, copied out of the working tree with their
paths changed to this repository's layout. In this layout they have been checked for syntax only.
