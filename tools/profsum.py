#!/usr/bin/env python3
"""Summarises the last `per-op timing` table of a radiance log taken with `profile-ops: true`: ms a step by op
group (trunk projections, output head, drafter, attention, small ops). usage: profsum.py LOG [steps]"""
import re, sys, collections
lines = open(sys.argv[1], errors="replace").read().splitlines()
starts = [i for i, l in enumerate(lines) if l.startswith("per-op timing")]
rows = []
for l in lines[starts[-1]:]:
    m = re.match(r"\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+(dev|host)\s+(\S+)\s+(\S+)\s+(.*)", l)
    if m: rows.append((int(m[1]), float(m[2]), float(m[3]), m[7]))
calls_max = max(r[0] for r in rows)
steps = int(sys.argv[2]) if len(sys.argv) > 2 else calls_max
def group(desc):
    op = desc.split()[0]; w = desc.split("#")[-1].split(" ", 1)[-1] if "#" in desc else ""
    d = "drafter " if "dflash" in w else ""
    for key in ("ffn_gate_up", "ffn_down", "attn_q", "attn_gate", "attn_k", "attn_v", "attn_output", "draft_head", "dflash.fc"):
        if key in w: return d + key if not key.startswith("d") else key
    if op == "logits_gemm": return "output head"
    if op.startswith("attn_") or op.startswith("qkv") or op == "kv_store": return d + "attention kernels (" + op + ")"
    return d + "small: " + op
g = collections.defaultdict(lambda: [0, 0.0])
for calls, total, us, desc in rows:
    k = group(desc); g[k][0] += calls; g[k][1] += total
tot = sum(v[1] for v in g.values())
print(f"{len(rows)} op rows, {steps} steps, {tot / steps:.2f} ms of summed kernel time a step")
for k, (calls, total) in sorted(g.items(), key=lambda kv: -kv[1][1]):
    if total / tot < 0.004: continue
    print(f"  {total / steps:7.3f} ms  {100 * total / tot:5.1f}%  {calls / steps:6.1f} calls/step  {1000 * total / calls:8.1f} us/call  {k}")
