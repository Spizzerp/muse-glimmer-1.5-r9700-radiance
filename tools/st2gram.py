#!/usr/bin/env python3
"""radiance CalibFull files (<stem>.safetensors: `hessian_upper`, f32 upper triangle packed row by row; metadata k,
rows, linears, optional domain) -> the quantiser's RADGRAM2 files, named after the container weight they fit:
  model.language_model.layers.N.mlp.down_proj     -> gram.r0.blk.N.ffn_down.bin
  model.language_model.layers.N.self_attn.o_proj  -> gram.r0.blk.N.attn_output.bin
  model.language_model.layers.N.mlp.gate_proj / up_proj (one input) -> gram.r0.blk.N.ffn_gate_up.bin
The attention input (q, gate, k, v) is not written: those weights are kept from the stock file.
usage: st2gram.py SRC_DIR DST_DIR"""
import json, os, re, struct, sys
import numpy as np
NAMES = {"mlp.down_proj": "ffn_down", "self_attn.o_proj": "attn_output", "mlp.gate_proj": "ffn_gate_up", "mlp.up_proj": "ffn_gate_up"}
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
n = 0
for fn in sorted(os.listdir(src)):
    if not fn.endswith(".safetensors"):
        continue
    with open(os.path.join(src, fn), "rb") as f:
        hl = struct.unpack("<Q", f.read(8))[0]
        hdr = json.loads(f.read(hl)); meta = hdr["__metadata__"]; t = hdr["hessian_upper"]
        k, rows, domain = int(meta["k"]), int(meta["rows"]), int(meta.get("domain", 0))
        outs = []
        for lin in meta["linears"].split(","):
            m = re.search(r"layers\.(\d+)\.(mlp\.down_proj|self_attn\.o_proj|mlp\.gate_proj|mlp\.up_proj)$", lin)
            if m and f"gram.r0.blk.{m.group(1)}.{NAMES[m.group(2)]}.bin" not in outs:
                outs.append(f"gram.r0.blk.{m.group(1)}.{NAMES[m.group(2)]}.bin")
        if not outs:
            continue
        a, b = t["data_offsets"]
        assert (b - a) // 4 == k * (k + 1) // 2, (fn, k, b - a)
        f.seek(8 + hl + a)
        tri = np.fromfile(f, dtype="<f4", count=k * (k + 1) // 2)
    full = np.zeros((k, k), dtype="<f4")
    full[np.triu_indices(k)] = tri            # row by row, k2 >= k1: numpy's order for the upper triangle
    del tri
    full += np.triu(full, 1).T                # mirror the strict upper triangle
    for i, o in enumerate(outs):
        p = os.path.join(dst, o)
        if os.path.exists(p): os.remove(p)
        if i == 0:
            with open(p, "wb") as fo:
                fo.write(b"RADGRAM2" + struct.pack("<IIQII", k, 0, rows, domain, 0)); full.tofile(fo)
            first = p
        else:
            os.link(first, p)
    n += 1
    print(fn, "k", k, "rows", rows, "domain", domain, "->", " ".join(outs), flush=True)
print("converted", n)
