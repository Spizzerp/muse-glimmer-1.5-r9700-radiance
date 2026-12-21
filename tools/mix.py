#!/usr/bin/env python3
"""Assemble a trunk that mixes the stock widths with the small-trunk widths, weight by weight, and score it.
Every weight already exists at both widths (the served file and ...-iq4rs-dfu4.rad), so the convert only copies
(seconds), then the file is scored against the official 8-bit reference (KL on the held-out corpus).
  mix.py NAME SPEC [--keep]      SPEC: comma list of KIND:LAYERS, KIND in gu (ffn_gate_up -> 3 bit),
                                 dn (ffn_down -> 3 bit), o (attn_output -> 4 bit); LAYERS like 0-51 or 8-23+40-51
                                 e.g.  gu:0-51   or   gu:12-39,dn:12-39
Appends one line to calib/mix-results.jsonl. The reference must exist: calib/kld-ref-official."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); MODELS = os.path.expanduser("~/models/radiance")
STOCK = "muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad"; SMALL = "muse-glimmer-1.5-30b-iq4rs-dfu4.rad"
KIND = {"gu": "ffn_gate_up", "dn": "ffn_down", "o": "attn_output"}
PARAMS = {"gu": 2 * 19968 * 6656, "dn": 19968 * 6656, "o": 6656 * 4096}; SAVED_BITS = {"gu": 1, "dn": 1, "o": 1}

def layers(s):
    out = []
    for part in s.split("+"):
        a, _, b = part.partition("-"); out += range(int(a), int(b or a) + 1)
    return out

def main():
    name, spec = sys.argv[1], sys.argv[2]; keep = "--keep" in sys.argv
    small = {l.split()[0]: l for l in open(f"{ROOT}/recipes/full-iq4rs-dfu4.recipe").read().splitlines() if l.strip()}
    lines, saved = [], 0
    for item in spec.split(","):
        k, _, ls = item.partition(":")
        rule = small[f"blk.*.{KIND[k]}.weight"]
        for l in layers(ls):
            lines.append(rule.replace("blk.*.", f"blk.{l}.", 1)); saved += PARAMS[k] * SAVED_BITS[k] / 8
    recipe = f"mix-{name}.recipe"
    open(f"{ROOT}/recipes/{recipe}", "w").write("\n".join(lines) + "\n" + open(f"{ROOT}/recipes/full-dfu4.recipe").read())
    out = f"muse-glimmer-1.5-30b-mix-{name}.rad"
    if not os.path.exists(f"{MODELS}/{out}"):
        r = subprocess.run([f"{HERE}/convert.sh", "radiance-dl/glimmer15/meta-bf16", recipe, out,
                            "--reuse", f"/m/radiance/{STOCK}", "--reuse", f"/m/radiance/{SMALL}"], capture_output=True, text=True)
        log = r.stdout + r.stderr
        fresh = len(re.findall(r"gptq rel", log))
        if r.returncode or fresh:
            print(f"{name}: convert rc={r.returncode}, {fresh} weights quantised afresh (expected 0)"); print(log[-600:]); sys.exit(1)
    subprocess.run([f"{HERE}/run_kld.sh", "score", out, f"{HERE}/kld-ref-official"], capture_output=True, text=True)
    log = subprocess.run(["docker", "logs", "radiance-glimmer"], capture_output=True, text=True); log = log.stdout + log.stderr
    m = re.search(r"KLD mean ([\d.]+)\s+median ([\d.]+)\s+p99 ([\d.]+)", log); t = re.search(r"top-1 agreement ([\d.]+)%", log)
    if not m:
        print(f"{name}: no KL in the log"); print(log[-800:]); sys.exit(1)
    row = {"name": name, "spec": spec, "saved_gb": round(saved / 1e9, 3), "kl_mean": float(m.group(1)), "p99": float(m.group(3)), "top1": float(t.group(1))}
    open(f"{HERE}/mix-results.jsonl", "a").write(json.dumps(row) + "\n"); print(json.dumps(row))
    if not keep:
        os.remove(f"{MODELS}/{out}")

if __name__ == "__main__":
    main()
