# Muse Glimmer 1.5 30B on a Radeon AI PRO R9700, through radiance

Runs Meta's [Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) (dense 30B, text,
image and video input, Apache-2.0) on one AMD Radeon AI PRO R9700 (32 GB, gfx1201) with the
[radiance](https://codeberg.org/StillDeadcode/radiance) engine, release 2.11.0, tuned for this card: new
code about 11 to 20% faster than the stock release with the community file, tool-call turns 10 to 27%, and
the decode step behind a long context almost twice as fast. It also runs the
[OBLITERATUS edit](https://huggingface.co/OBLITERATUS/Muse-Glimmer-1.5-30B-OBLITERATED) of the same model,
which stock radiance cannot read properly.

radiance 2.11.0 serves the official model as released, with
[Danielkgr's IQ4R file](https://huggingface.co/Danielkgr/Muse-Glimmer-1.5-30B-IQ4R-Radiance). What this
repository adds:

- **A smaller, re-calibrated model file, made on the card.** The drafter at 4 bits instead of 8, and the
  trunk's MLP weights at 3 bits (attention output at 4) quantised against calibration data recorded here,
  because none is published. Fewer bytes are read each step, and on this model the step is bytes: the trunk
  already reads at the card's memory speed.
- **Settings measured for one card**: block verification of the drafted tokens (same output distribution,
  more tokens accepted a step), chained launches off, two open radiance pull requests in the build.
- **Two patches to radiance's reply parser** (`patches/`) for the OBLITERATUS fine-tune, which writes its
  answers and tool calls without the recipient marker the released model uses. Without them the whole reply
  lands in the reasoning field and no tool call is found.
- **The tools**: conversion on the card in minutes, recording Hessians, KL against an 8-bit reference,
  mixing weight widths layer by layer, a tool-call probe.
- **Measurements** of stock 2.11.0 against this build on the same card in one sitting, and a list of
  everything that was tried and dropped with the number that dropped it.

No weights are distributed; [docs/CONVERT.md](docs/CONVERT.md) says how each file is made from public
checkpoints.

**The trade, stated plainly.** The smaller trunk is further from the full-precision model than the 4-bit
file it replaces: KL divergence against an 8-bit conversion rises from 0.0139 to 0.0242 and top-1 agreement
falls from 97.06% to 96.18%. On the one task-level test run here (a chess game built through a coding
agent, 159 hidden tests) both score 159 of 159. `./run.sh official-4bit` serves the 4-bit trunk with every
other gain and is about 8% slower.

![Benchmark card](media/glimmer-build.gif)

**Status: unofficial and experimental.** Tested on one machine. Not affiliated with Meta, OBLITERATUS,
Danielkgr, the radiance project or AMD. The patches have not been submitted to radiance. Version 0.1.0,
21 December 2026.

Source and issues: https://github.com/Spizzerp/muse-glimmer-1.5-r9700-radiance ·
mirror: https://huggingface.co/spizzerp/muse-glimmer-1.5-r9700-radiance

## What you get

Measured on one R9700 that drives no display, 200K tokens of context, four conversations, thinking off
unless stated. "Stock" is the unmodified `stilldeadcode/radiance:2.11.0` image with Danielkgr's file as
published. Both were run the same day, 21 December 2026.

| | This build | Stock 2.11.0 |
|---|---|---|
| Writing new code (40 prompts), temperature 0 | 190 tok/s | 171 |
| ... at the model's own sampling (temperature 1) | 183 tok/s | 152 |
| File edits, temperature 0 / sampled | 390 / 381 tok/s | 361 / 360 |
| Tool-call turns, temperature 0 / sampled | 94 / 95 tok/s | 86 / 74 |
| Writing prose, temperature 0 / sampled | 93 / 96 tok/s | 79 / 66 |
| The 91-prompt set end to end, temperature 0 / sampled | 346 / 380 s | 402 / 452 s |
| Code panel (8 prompts), temperature 0 | 288 tok/s | 248 |
| One decode step | 32.9 ms | 36.9 ms |
| One decode step behind a 63K-token context | 46 ms (4-bit trunk, 20 Dec) | 84 ms |
| BetterBench 0.6.1, weighted, thinking as served | 160 tok/s | 128 |
| BetterBench, thinking off | 182 tok/s | 160 |
| Total with 1 / 2 / 4 requests (BetterBench, as served) | 140 / 218 / 271 tok/s | 109 / 180 / 252 |

| | |
|---|---|
| Reading a new prompt | 2,560 to 2,970 tok/s (the same as stock): a 47K-token prompt in 18.4 s |
| Long context | lines planted at 50% and 95% of a 76K and a 152K-token document quoted exactly |
| Context | 200,000 tokens a conversation, 800,000 cached in all |
| Requests at once | 4 |
| Images | yes (checked with two small images) |
| Start-up | about 5 s |
| On the card | 16.1 GiB of weights, 5.3 GiB of cache |
| In system RAM | about 2.5 GiB: the token embedding and the vision tower |
| A coding-agent session | chess game in five stages through opencode: 159 of 159 hidden tests in 19.0 minutes, thinking as served |

The first six rows are the 91 prompts of `tools/speedset.py`; the sampled figures are one seed, and across
three seeds the gains vary by a few points (see [docs/RESULTS.md](docs/RESULTS.md), which has every number
with its method and limits). BetterBench samples its answers and its categories vary by 20 to 40% from pass
to pass; with thinking as served nearly every reply is cut off while the model is still thinking, so that
figure measures thinking speed.

Where the speed comes from, in the order it was found:

1. radiance pull request #1433 (Kezi): the decode step no longer slows behind a long context.
2. The drafter at 4 bits: 1.5 ms less a step, the same number of drafts accepted.
3. Block verification: the output distribution is unchanged and about 5% more code comes out a second at
   real sampling, 9% more on tool calls; nothing changes at temperature 0.
4. The small trunk: 2.8 GB fewer bytes a step of 14, the step 8% shorter.

There is no kernel patch. The trunk's GEMMs read at 500 to 560 GB/s, the small operations cost about a
microsecond each, and a wider verify window costs nothing, so the step is set by how many bytes it reads
([docs/TRIED.md](docs/TRIED.md)).

## The OBLITERATUS edit

`./run.sh obliterated` serves `OBLITERATUS/Muse-Glimmer-1.5-30B-OBLITERATED`, an edit of the same model with
refusals removed. It differs from the official checkpoint in exactly 88 weights, so its file is the
official one with those 88 quantised again, against Hessians recorded on the card.

![Benchmark card, OBLITERATUS edit](media/glimmer-obliterated.gif)

| | OBLITERATUS edit, this build |
|---|---|
| Writing new code, temperature 0 / sampled | 151 / 145 tok/s |
| File edits, temperature 0 | 384 tok/s |
| Code panel, temperature 0 | 190 tok/s |
| BetterBench weighted, thinking as served / off | 106 / 173 tok/s |
| Total with 1 / 2 / 4 requests (as served) | 96 / 152 / 197 tok/s |
| Chess build through opencode | 120 of 159 hidden tests in 20.3 minutes (0 of 159 before the parser patches) |
| KL against its own 8-bit conversion | 0.0084, top-1 97.67% (0.0107 with the 88 weights quantised without Hessians) |

What to know before using it:

- **Its reply format differs from the released model's.** Its fine-tune was trained on answers written as
  `<|start|>assistant<|message|>...` without ` to=user`, and it writes tool calls as
  `...<|message|>NAME<|message|><atem:function_calls>`, sometimes with the marker repeated or on its own.
  The two patches make radiance read all of that; the released model's replies are read exactly as before.
- **It is a weaker agent than the official model.** In the chess build it ended some turns early by
  repeating an earlier system note word for word, once wrote a call without its opening tags and once named
  a tool `read.read`. In a 12-request tool probe it made 10 calls; the official model 12. Use the official
  model for agent work.
- **Calibration matters for it.** With the 88 edited weights quantised without Hessians it made 4 calls in
  the probe of that day where its 8-bit conversion made 9, with `<atem<atem<atem...` loops in the raw text.
- It stays on the 4-bit trunk: on the small trunk its KL doubles and it looped twice in the probe.
- Its refusal behaviour was not tested here. Read its model card and licence terms before use.

## Requirements

- Radeon AI PRO R9700 (gfx1201). Other cards are untested.
- Linux with the `amdgpu` driver (tested on kernel 7.2), Docker with buildx (rootless works) able to pass
  `/dev/kfd` and `/dev/dri` to a container.
- Serving: about 3 GiB of free system RAM. Making the files: 96 GB of RAM is what was tested (recording the
  Hessians holds 62 GB), and numpy for one script.
- Disk: 20 to 23 GB a model file; while making them, 56 GB a BF16 checkpoint, 49 GB of Hessians and 96 GB of
  converted Hessians that can be deleted afterwards. About 25 GB for the build.
- The card should not drive your display: the server takes about 23 of 32 GB, the 8-bit reference 29.

## Install and run

```bash
./build.sh        # clones radiance v2.11.0, fetches pull requests #1433 and #1500, applies patches/, builds and tests
hf download Danielkgr/Muse-Glimmer-1.5-30B-IQ4R-Radiance Muse-Glimmer-1.5-30B-IQ4R.rad --local-dir ~/models/radiance
mv ~/models/radiance/Muse-Glimmer-1.5-30B-IQ4R.rad ~/models/radiance/muse-glimmer-1.5-30b-iq4r-danielkgr.rad
# make the files: docs/CONVERT.md (5 minutes for the 4-bit-drafter file, about 2 h 20 min more for the small trunk)
./run.sh          # OpenAI-compatible server on http://127.0.0.1:18994, model name glimmer
curl -s http://127.0.0.1:18994/v1/chat/completions -H 'Content-Type: application/json' -d '{
  "model": "glimmer", "messages": [{"role": "user", "content": "Hello"}]}'
docker stop -t 60 glimmer-radiance
```

`run.sh` presets: `official` (default), `official-4bit`, `obliterated`. Settings (environment variables):
`IMAGE`, `MODELS`, `FILE`, `PORT`, `NAME`, `SEQS`, `CTX`, `REASONING`. The server is ready when
`GET /health` answers 200.

**Thinking.** The model thinks before it answers unless told not to, at its own default level `xhigh`.
A request lowers it with `reasoning_effort` (`low`, `medium`, `high`) or turns it off with
`"chat_template_kwargs": {"enable_thinking": false}`; `REASONING=none ./run.sh` makes off the server's
default. With tools in the request the template never switches thinking fully off.

**Sampling.** The model's defaults are temperature 1.0, top-p 0.95, top-k 64. Drafting accepts more at
temperature 0 (8.9 tokens a step on the code panel) than at those defaults (about 7 to 8.5).

**Chained launches** are switched off by `run.sh` (`RADIANCE_AQL_CHAIN=0`). Pull request #1500 turns them on
for this plugin, which is a gain across several cards and a 2.3% loss on one.

## What is in here

| | |
|---|---|
| `build.sh` | builds the image; checks that the patched source tree is the measured one |
| `patches/` | the two parser patches (against 2.11.0 + #1433 + #1500) |
| `run.sh` | the launcher with the measured settings |
| `tools/convert.sh`, `recipes/`, `templates/` | conversion on the card; the stock file's recipe and patched chat template |
| `tools/gen_traffic.py`, `build_corpus.py`, `run_calib.sh`, `st2gram.py` | calibration data: traffic, corpus, Hessians, the quantiser's format |
| `tools/run_kld.sh`, `mix.py`, `toolprobe.py` | KL against an 8-bit reference, mixed-width trunks, the tool-call probe |
| `tools/exp.sh`, `stepprof.py`, `speedset.py`, `betterbench.sh`, `bbsum.py`, `profsum.py` | the speed measurements |
| `docs/RESULTS.md` | every number, how it was measured, what it does not show |
| `docs/CONVERT.md` | making the files |
| `docs/TRIED.md` | what was kept and what was dropped, with numbers |
| `results/` | the raw runs |
| `media/` | the cards and their sources |

## Limits

- One machine, one card. Every figure is from 20 and 21 December 2026.
- Sampled speeds depend on the seed: across three seeds the small trunk's code gain over the 4-bit trunk
  was +10.9 to +13.7% (median of 40 prompts), block verification's +3.8 to +5.4%.
- Speed at temperature 0 is comparable only inside one day: the template prints the current date in the
  system prompt, which changes the text and with it how much the drafter gets right.
- Quality was measured as KL against an 8-bit conversion on 75,520 held-out positions of generated text, a
  12-request tool probe, and one chess build a configuration. No benchmark of answer quality was run, and
  one build cannot show "equal", only "not worse on this task".
- The calibration traffic was written by the official model itself and by 60 files from one machine.
- The scripts in `tools/` are the ones used, with paths changed to this layout; here they were checked for
  syntax only. `build.sh` was run from a clean clone; its image gave the same text on the code panel as the
  measured one (same 3,818 tokens, 8.92 a step).
- Not run: a soak with four full-length conversations, video input, anything above 200K tokens.

## Credits and licences

Model: Meta Superintelligence Labs (Apache-2.0, with its usage policy). Drafter: Meta's DFlash-2 assistant.
IQ4R conversion and the patched chat template: Danielkgr. OBLITERATUS edit: OBLITERATUS. Engine: radiance by
StillDeadcode and contributors (Apache-2.0); pull request #1433 by Kezi, #1500 by pearce. Benchmark:
BetterBench by GGZ14. The patches and scripts here are under the Apache License 2.0 ([LICENSE](LICENSE),
[NOTICE](NOTICE)).
