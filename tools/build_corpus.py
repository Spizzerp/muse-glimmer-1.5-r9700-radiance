#!/usr/bin/env python3
"""traffic.jsonl (gen_traffic.py) -> calib-corpus.jsonl (85% of the conversations, for the Hessians) and
kld-corpus.jsonl (the other 15%, held out, scored from the first generated token on).
The model's BOS is put in front of every document: the engine tokenises a corpus line with nothing prepended.
usage: build_corpus.py traffic.jsonl OUT_DIR"""
import json, os, random, sys
BOS = "<|begin_of_text|>"
rows = [json.loads(l) for l in open(sys.argv[1])]
rows = [r for r in rows if "error" not in r and r.get("usage")]
random.Random(7).shuffle(rows)
by_kind = {}
for r in rows:
    by_kind.setdefault(r["source"].rsplit("-", 1)[0], []).append(r)
cal, kld = [], []
for kind, rs in sorted(by_kind.items()):          # the same share of every kind in both
    n = max(1, round(len(rs) * 0.15))
    kld += rs[:n]; cal += rs[n:]
os.makedirs(sys.argv[2], exist_ok=True)
with open(os.path.join(sys.argv[2], "calib-corpus.jsonl"), "w") as f:
    for r in cal:
        f.write(json.dumps({"prompt": BOS + r["prompt"], "source": r["source"]}) + "\n")
with open(os.path.join(sys.argv[2], "kld-corpus.jsonl"), "w") as f:
    for r in kld:
        f.write(json.dumps({"prompt": BOS + r["prompt"], "source": r["source"], "score_from": r["usage"]["prompt_tokens"]}) + "\n")
tok = lambda rs: sum(r["usage"]["total_tokens"] for r in rs)
print(f"calib: {len(cal)} documents, about {tok(cal)} tokens; kld: {len(kld)} documents, about {tok(kld)} tokens "
      f"({sum(r['usage']['completion_tokens'] for r in kld)} scored)")
print({k: len(v) for k, v in sorted(by_kind.items())})
