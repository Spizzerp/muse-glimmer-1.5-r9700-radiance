#!/usr/bin/env python3
"""One line of JSON per BetterBench log (the markdown summary the tool prints): decode by category, the weighted
figure, first token, concurrency and cold prompt reading. usage: bbsum.py LOG [LOG ...]"""
import json, re, sys
def parse(path):
    t = open(path).read(); out = {"log": path.split("/")[-1], "decode": {}, "ttft_ms": None, "weighted": None, "conc": [], "prefill": []}
    for m in re.finditer(r"^\| (chat|code|file_edit|json|math|prose|reasoning|summarization) \| \d+ \|(.*)$", t, re.M):
        cells = [c.strip().rstrip("†") for c in m.group(2).split("|")]      # TTFT p50, p99, update p50, p99, tok/update, decode, IQR, CV
        if len(cells) >= 6 and m.group(1) not in out["decode"]:
            out["decode"][m.group(1)] = float(cells[5]); out.setdefault("tok_per_update", {})[m.group(1)] = float(cells[4])
    m = re.search(r"decode t/s median ≈ \*\*([\d.]+)\*\*, update p99 ≈ \*\*([\d.]+) ms\*\*, TTFT p50 ≈ \*\*([\d.]+) ms", t)
    if m: out["weighted"], out["update_p99_ms"], out["ttft_ms"] = float(m.group(1)), float(m.group(2)), float(m.group(3))
    for m in re.finditer(r"^\| (\d) \| (\d+)/(\d+) \| ([\d.]+) \| ([\d.]+) \| [^|]* \| ([\d.]+) \|", t, re.M):
        out["conc"].append({"level": int(m.group(1)), "ok": int(m.group(2)), "of": int(m.group(3)), "total_tps": float(m.group(4)), "per_request_tps": float(m.group(6))})
    for m in re.finditer(r"^\| (\d+) \| (\d+) \| ([\d.]+) \| [^|]* \| ([\d.]+) \|", t, re.M):
        out["prefill"].append({"target": int(m.group(1)), "prompt_tokens": int(m.group(2)), "ttft_ms": float(m.group(3)), "tps": float(m.group(4))})
    m = re.search(r"Stopped at `max_tokens`: \*\*(\d+)/(\d+)\*\*", t)
    if m: out["stopped_at_max_tokens"] = [int(m.group(1)), int(m.group(2))]
    out["errors"] = len(re.findall(r"^ *!", t, re.M))
    return out
for p in sys.argv[1:]:
    print(json.dumps(parse(p)))
