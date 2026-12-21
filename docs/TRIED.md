# What was tried, kept and dropped

Every experiment was one change against the current best, with a control run before and after it, on one
R9700. Speed at temperature 0 is compared only inside one day: the model's template prints the current date
in the system prompt, so the text (and with it the drafter's acceptance) changes overnight. At real sampling
(temperature 1, top-p 0.95, top-k 64, the model's own defaults) a candidate is compared with the control of
the same seed on the 91-prompt set; the 8-prompt code panel swings from 5.6 to 7.1 accepted tokens a step
between two seeds and is not used for sampled comparisons.

## Kept

| change | what it gives | evidence |
|---|---|---|
| radiance pull request #1433 (Kezi) | decode step behind a 63K-token context 83.8 → 46.0 ms; thinking-off through the template | radiance's `diagnose`, stock against patched |
| chained launches off (`RADIANCE_AQL_CHAIN=0`) | pull request #1500 turns them on for this plugin; on one card they cost 2.3% of step time | 36.79 against 37.64 / 37.74 ms |
| drafter at 4 bits | step -1.5 ms; code +6% at temperature 0, +7% median at real sampling; acceptance unchanged (8.71 against 8.67 tokens a step) | controls identical both sides |
| block verification of the drafted chain (`draft-verify: block`) | same output distribution; code +4.6% median / +1.3% pooled, tool calls +9%, prose +16% over three seeds; nothing at temperature 0 | three seeds, same-seed controls |
| small trunk (MLPs 3 bits, attention output 4 bits, our Hessians) | step -7.8%; code +12% median / +10% pooled over three seeds | three seeds; chess build 159/159 on both trunks |
| reply parser patches (this repository) | the OBLITERATUS fine-tune's replies are read at all: its chess build went from 0 to 120 of 159 | parser tests, chess build |

## Dropped, with the number that dropped it

| change | result |
|---|---|
| token-wise coupled sampling (`draft-coupling: on`) | two seeds: code +1.7% / -3% and -2.7% / -2.5%; it moves speed to prose and tool calls |
| traversal verification | same as block within noise (code +4.4% / +1.1%), edits -1.1% on average; block kept |
| `draft-suffix: on` | edits -43% (its host-built step displaces the block drafter where text repeats) |
| `draft-window: adaptive` | code panel 200.6 against 234-237 tok/s |
| `draft-hybrid: on` | no effect (233.2 against 234-237) |
| 7 drafts instead of 15 | 164 against 235 tok/s; the step is no shorter (the verify width is free) |
| 11 drafts | the server refuses to start; only 15 and 7 exist for this drafter |
| no drafter | 35 tok/s; a 28.5 ms step with one row |
| drafter MLPs at 3 bits (upstream's drafter recipe) | step -0.24 ms, acceptance -1 to -1.6%: no gain |
| block verification on the OBLITERATUS file | one seed: code +3%, edits -8%, the set 3% longer; not switched on |
| small trunk on the OBLITERATUS file | KL doubles (0.0084 → 0.0179), two loops in the tool probe; kept on its 4-bit trunk |
| rad-tune | reaches only small bf16 GEMMs, the 2-bit draft head and top-k; the trunk has no tunables |
| a sub-8-bit output head | the kernels exist (`logits_gemm_iqr`, the vocabulary-class head) but the Glimmer plugin declares only a bf16 or int8 head; `rad-convert --plan-only` refuses i6 / i5 / i4 and table codes. About 1 ms a step if the plugin learned it |

## Why there is no kernel patch

`profile-ops` adds about 6.7 µs to every launch (a one-row step is 28.5 ms unprofiled while its operations
sum to 37.2 ms profiled, over about 1,300 launches). With that taken out:

- the MLP gate/up GEMM reads 132.9 MB in 238 µs, 559 GB/s; MLP down 515; attention q and gate 498; attention
  output (5-bit codes) 432. The trunk is at the card's memory speed everywhere;
- a small operation (norm, add, rotary, ...) costs about 1 µs, and all 830 of them in a step under 1 ms, so
  fusing them buys nothing;
- 8 and 16 verify rows have the same step time: the step is set by the bytes read, not by the rows.

So the remaining levers were bytes (the drafter at 4 bits, the small trunk) and accepted tokens a step
(block verification). The 3-bit trellis kernel reads slower per byte (about 486 GB/s), which is why 3-bit
MLPs give 14% of MLP time rather than 25%.

## Where the small trunk's cost sits

KL against an 8-bit conversion of the same model, 75,520 held-out positions; the served 4-bit trunk is at
0.01390 (top-1 97.06%). Every weight exists at both widths, so mixes are assembled by copying.

| swapped to the small width | bytes saved a step | KL | top-1 | step |
|---|---:|---:|---:|---:|
| nothing (4-bit trunk) | 0 | 0.01390 | 97.06% | 35.5 ms |
| attention output, all layers | 0.18 GB | 0.01396 | 96.98% | 35.3 |
| + MLPs in layers 0-19 ("mix A") | 1.17 GB | 0.01493 | 96.96% | 34.3 |
| + the next cheapest blocks ("mix B") | 1.77 GB | 0.01730 | 96.76% | 33.6 |
| everything (the small trunk) | 2.77 GB | 0.02422 | 96.18% | 32.8 |

Swapping one block of four layers at a time, MLP gate/up costs +0.0003 to +0.0010 in layers 20-51 and about
nothing below; MLP down the same pattern at half the size. The single-block figures do not add up (changes of
±0.0001 are cross terms with the error already there), so a mix has to be measured as a whole.
About 1 ms of step time per GB saved.
