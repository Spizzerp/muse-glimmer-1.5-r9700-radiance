# Results

One machine: Radeon AI PRO R9700 (32 GB, gfx1201, driving no display), a 24-core desktop CPU, 96 GB of RAM,
Linux 7.2, rootless Docker. Server settings throughout: four requests at once, 200,000 tokens a conversation,
int8 KV cache, the DFlash-2 drafter proposing 15 tokens a step. "Stock" is `stilldeadcode/radiance:2.11.0`
with Danielkgr's IQ4R file as published. "This build" is the image `build.sh` makes, chained launches off,
with the files of [CONVERT.md](CONVERT.md): for the official model the small trunk with the 4-bit drafter and
block verification; for the OBLITERATUS edit its calibrated 4-bit file, token-wise verification.
Raw runs are in `results/`.

## Speed, 21 December 2026, one sitting

`tools/exp.sh`: the code panel (`stepprof.py`: eight code prompts, thinking off, median tok/s, milliseconds
and accepted tokens a decode step) and the 91 prompts of `speedset.py` (40 code, 12 edits, 12 tool-call
turns, 12 prose, 8 data, 7 other; thinking off; median tok/s per kind, and for code also the pooled figure,
all tokens over all time).

### Temperature 0

| | panel tok/s | ms a step | tokens a step | code median / pooled | edits | tool calls | prose | data | 91 prompts |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| stock | 248.2 | 36.85 | 7.78 | 170.8 / 165.4 | 360.9 | 86.0 | 79.1 | 175.4 | 402.4 s |
| **this build, official** | 288.1 | 32.92 | 8.92 | 190.1 / 187.2 | 389.7 | 94.4 | 93.3 | 222.0 | 346.4 s |
| this build, OBLITERATUS | 189.7 | 35.60 | 7.01 | 150.9 / 149.4 | 384.4 | 136.3 | 72.0 | 168.9 | 380.4 s |

### The model's own sampling (temperature 1, top-p 0.95, top-k 64), seed 1

| | panel tok/s | ms a step | tokens a step | code median / pooled | edits | tool calls | prose | data | 91 prompts |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| stock | 181.9 | 37.60 | 6.29 | 152.3 / 145.0 | 360.1 | 74.3 | 65.9 | 152.8 | 452.0 s |
| **this build, official** | 255.1 | 33.37 | 8.55 | 183.0 / 168.9 | 380.8 | 94.5 | 95.6 | 200.3 | 380.0 s |
| this build, OBLITERATUS | 233.1 | 35.80 | 7.87 | 145.3 / 140.9 | 371.3 | 126.5 | 72.2 | 143.2 | 403.3 s |

The OBLITERATUS model's tool-call figure is not comparable with the official model's: it often answers a
tool-call prompt in plain text, which is a different and faster reply.

The panel is not reliable for sampled runs (its accepted tokens a step moved from 5.6 to 7.1 between two
seeds on the same build); the 91-prompt columns are the ones to read there.

### Step by step, each against controls run before and after it

Sampled figures are the change against the control of the same seed on the 91 prompts, code as
median / pooled. The base of each row is the row above it.

| step | temperature 0 | real sampling |
|---|---|---|
| radiance PR #1433 over stock 2.11.0 | step 36.7 → 36.8 ms at an empty context; **83.8 → 46.0 ms behind 63K tokens** | |
| chained launches off (PR #1500 turns them on) | 36.79 against 37.64 / 37.74 ms | |
| drafter at 4 bits | panel 269.3 against 253.9 / 252.8 tok/s, step 35.21 against 36.76 / 36.91 ms | code +6.9% / +4.6%, edits +3.9%, tools +4.4%, prose +5.8% (one seed, controls identical) |
| block verification | panel 253.5 against 253.6 / 253.8 (no change) | three seeds: code +4.7 / +3.8 / +5.4% median, +1.8 / +1.1 / +1.1% pooled; edits -0.7 / -6.2 / +8.1%; tools +12 / +7 / +9%; prose +30 / +20 / -2% |
| small trunk | panel 289.7 against 254.1 / 254.3, step 32.73 against 35.53 / 35.49 ms | three seeds: code +13.7 / +12.1 / +10.9% median, +6.5 / +9.4 / +14.6% pooled; edits +4 / +3 / +13%; tools +12 / +6 / +7% |
| small trunk and block verification together | | one seed against the 4-bit trunk without block: code +23% / +13%, tools +21%, the set -14.5% |

## BetterBench 0.6.1

20 measured passes a category, concurrency 1 / 2 / 4, BetterBench's own sampling. `tools/betterbench.sh`.
"As served" is the model's default thinking (`xhigh`): nearly every reply then stops at the token limit
while still thinking, so the figures are thinking speed. "Off" is `reasoning-effort: none` as the server's
default.

| run | weighted | code | reasoning | prose | json | file edit | summary | chat | math | first token | 1 / 2 / 4 at once, total | cut off |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| stock, as served | **128.0** | 111 | 110 | 87 | 167 | 146 | 200 | 154 | 152 | 178 ms | 109 / 180 / 252 | 158 of 160 |
| **official, as served** | **159.6** | 142 | 127 | 121 | 193 | 204 | 240 | 219 | 182 | 167 ms | 140 / 218 / 271 | 159 of 160 |
| OBLITERATUS, as served | **105.7** | 111 | 76 | 61 | 148 | 135 | 126 | 74 | 149 | 175 ms | 96 / 152 / 197 | 98 of 160 |
| stock, off | **160.2** | 188 | 78 | 57 | 220 | 211 | 257 | 101 | 201 | 157 ms | 107 / 154 / 198 | 35 of 160 |
| **official, off** | **181.7** | 219 | 102 | 72 | 239 | 251 | 241 | 109 | 250 | 148 ms | 119 / 176 / 205 | 43 of 160 |
| OBLITERATUS, off | **173.1** | 218 | 77 | 56 | 275 | 270 | 155 | 66 | 190 | 143 ms | 97 / 150 / 183 | 20 of 160 |

The weighted figure is BetterBench's (code 0.3, reasoning 0.2, prose 0.15, json 0.15, file edit 0.1,
summary 0.1). Its categories have a coefficient of variation of 17 to 61% across passes on this model, so
single categories are rough. No run had a failed request.

Cold prompt reading (nothing cached), tokens a second by prompt length:

| run | 1.7K | 6.1K | 12K | 24K | 47K |
|---|---:|---:|---:|---:|---:|
| stock, as served | 2,776 | 2,872 | 2,857 | 2,762 | 2,557 |
| **official, as served** | 2,780 | 2,890 | 2,874 | 2,770 | 2,564 |
| OBLITERATUS, as served | 2,768 | 2,883 | 2,856 | 2,762 | 2,558 |
| stock, off | 2,991 | 2,943 | 2,891 | 2,782 | 2,567 |
| **official, off** | 2,971 | 2,959 | 2,902 | 2,781 | 2,572 |
| OBLITERATUS, off | 3,011 | 2,944 | 2,895 | 2,779 | 2,569 |

Prompt reading is the same in every build: nothing here touches it.

## Closeness to the full-precision model

KL divergence of the next-token distribution against an 8-bit conversion of the same checkpoint (IQ8R,
round to nearest; 28.5 GiB on the card, measured without the drafter), over 75,520 positions of 68 held-out
conversations (`tools/run_kld.sh`). The held-out text was written by the official model, so the two models'
figures are not comparable with each other, only inside one model.

| official model | KL mean | p99 | top-1 agreement | tool probe: calls of 12 | chess build |
|---|---:|---:|---:|---:|---:|
| 4-bit trunk (Danielkgr), our 4-bit drafter | 0.01390 | 0.209 | 97.06% | 12 | 159 / 159, 20.9 min |
| **small trunk** (served) | 0.02422 | 0.376 | 96.18% | 12 | 159 / 159, 19.0 min |

| OBLITERATUS edit | KL mean | p99 | top-1 agreement | tool probe: calls / no call / loop | chess build |
|---|---:|---:|---:|---:|---:|
| 8-bit reference | 0 | | 100% | 9 / 3 / 0 (20 Dec) | |
| 4-bit, the 88 edited weights without Hessians | 0.01071 | 0.148 | 97.27% | 4 / 7 / 1 (20 Dec) | |
| **4-bit, the 88 against our Hessians** (served) | 0.00844 | 0.120 | 97.67% | 7 / 4 / 1 (20 Dec), 10 / 2 / 0 (21 Dec) | 0 / 159 before the patches, 120 / 159 with both |
| small trunk | 0.01787 | 0.248 | 96.57% | 10 / 0 / 2 (21 Dec) | 135 / 159 with the first patch, 140 / 159 with both |

- The tool probe (`tools/toolprobe.py`) is 6 questions at two reasoning efforts with three tools, sampled.
  Its prompts carry the date, so the two days are different tests. The official model made 12 of 12 on both.
- The chess build is one run a row: a chess game in five milestones through opencode, each with a time cap,
  graded by 159 hidden tests, thinking as served. The same harness scored 159 / 159 for other models on this
  card in 41 and 50 minutes. The OBLITERATUS runs differ by more between runs than between files.
- Where the small trunk's KL comes from, layer by layer, and the mixes in between: [TRIED.md](TRIED.md).

## Long context, images, memory

- Two lines planted at 50% and 95% of a document of numbered filler records, asked for verbatim, thinking
  off, temperature 0: both quoted exactly at 76,294 tokens (32 s end to end) and at 152,495 tokens (79 s),
  on the served official build.
- Decode step by context depth (radiance's `diagnose`, 20 Dec, 4-bit trunk): 40 / 43 / 44 / 46 ms at
  1K / 4K / 16K / 63K tokens with PR #1433; stock 40 / 44 / 52 / 84 ms.
- One image request answered correctly on each of two small images (0.6 and 1.1 s).
- On the card: 16.1 GiB of weights (official, small trunk) or 18.7 GiB (OBLITERATUS), 5.3 GiB of KV cache for
  4 x 200K tokens, 9.0 or 6.4 GiB free after loading. 2.5 GiB in system RAM. Loads in 4 to 6 s.

## What these numbers do not show

- Answer quality beyond the three proxies above. No coding benchmark, no refusal test of the OBLITERATUS edit.
- Variation between machines, driver versions or ambient temperature (the card's hotspot sat at 90 to 99 C).
- Behaviour with four full-length conversations at once for long periods, video input, or more than 200K tokens.
