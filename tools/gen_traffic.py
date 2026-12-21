#!/usr/bin/env python3
"""Real traffic for a calibration or KL corpus: the 388 train prompts (not the 91 test prompts) answered by the
served model at its recommended sampling, half with thinking off and half with thinking on, then long documents
found on this machine (public code and docs) given to the model for a review. Each finished conversation is rendered
by the server's own chat template (/apply-template) and written as one {"prompt", "source", "score_from"} line,
which is what radiance's calib-corpus and kld-corpus read.
usage: gen_traffic.py URL OUT.jsonl [--model glimmer] [--long N] [--workers 4] [--limit N]"""
import concurrent.futures as cf, glob, json, os, random, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TRAIN = os.path.join(HERE, "data", "prompts-train.json")
LONG_GLOBS = ["/usr/lib/python3.*/[a-z]*.py", "/usr/lib/python3.*/asyncio/*.py", "/usr/lib/python3.*/email/*.py",
              "/usr/include/*.h", "/usr/include/c++/*/bits/*.h", "/usr/share/doc/*/*.md", "/usr/share/doc/*/README*",
              "/usr/lib/node_modules/*/lib/*.js", "/usr/share/doc/*/*.txt", "/usr/share/doc/*/*.html"]
ASKS = ["Review this file. List concrete bugs or risks with line references, then suggest the two most valuable changes.",
        "Explain what this file does, its main entry points, and how the pieces fit together.",
        "Write unit tests for the most important behaviour in this file.",
        "Summarise this document in ten bullet points for someone who has to maintain it."]


def opt(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def post(url, body, timeout=1800):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def long_docs(n, rng):
    files = sorted({f for g in LONG_GLOBS for f in glob.glob(g)})
    rng.shuffle(files)
    out, per_ext = [], {}
    for f in files:
        try:
            size = os.path.getsize(f)
            if not 24_000 <= size <= 70_000:      # about 6K to 18K tokens
                continue
            text = open(f, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        ext = f.rsplit(".", 1)[-1]
        per_ext[ext] = per_ext.get(ext, 0) + 1
        if per_ext[ext] > max(4, n // 4):         # no one file type more than a quarter of the long documents
            continue
        ask = ASKS[len(out) % len(ASKS)]
        out.append({"kind": "long", "tools": None, "kwargs": {},
                    "messages": [{"role": "user", "content": f"{ask}\n\nFile `{os.path.basename(f)}`:\n\n```\n{text}\n```"}]})
        if len(out) == n:
            break
    return out


def one(url, model, i, p):
    think = i % 2 == 1
    body = {"model": model, "messages": p["messages"], "max_tokens": 1400 if p["kind"] != "long" else 700,
            "temperature": 1.0, "top_p": 0.95, "top_k": 64, "seed": 1000 + i}
    if p.get("tools"):
        body["tools"] = p["tools"]
    if think:
        body["reasoning_effort"] = ("low", "medium")[(i // 2) % 2]
    else:
        body["enable_thinking"] = False
    try:
        r = post(url + "/v1/chat/completions", body)
        m = r["choices"][0]["message"]
        reply = {"role": "assistant", "content": m.get("content") or ""}
        if m.get("reasoning_content"):
            reply["reasoning_content"] = m["reasoning_content"]
        if m.get("tool_calls"):
            reply["tool_calls"] = [{"id": t.get("id"), "type": "function", "function": {
                "name": t["function"]["name"], "arguments": json.loads(t["function"]["arguments"] or "{}")}}
                for t in m["tool_calls"]]
        render = {"model": model, "messages": p["messages"] + [reply], "add_generation_prompt": False}
        if p.get("tools"):
            render["tools"] = p["tools"]
        if think:
            render["reasoning_effort"] = body["reasoning_effort"]
        text = post(url + "/apply-template", render)["prompt"]
        start = post(url + "/apply-template", {**{k: v for k, v in body.items() if k in ("model", "messages", "tools", "reasoning_effort", "enable_thinking")}})["prompt"]
        return {"prompt": text, "source": f"{p['kind']}-{i}", "prompt_chars": len(start), "think": think,
                "usage": r.get("usage"), "finish": r["choices"][0].get("finish_reason")}
    except Exception as e:                           # one bad request does not end the run
        return {"error": f"{type(e).__name__}: {e}"[:300], "source": f"{p['kind']}-{i}"}


def main():
    url, path = sys.argv[1].rstrip("/"), sys.argv[2]
    model, workers = opt("--model", "glimmer"), opt("--workers", 4)
    rng = random.Random(20261220)
    prompts = json.load(open(TRAIN)) + long_docs(opt("--long", 60), rng)
    prompts = prompts[:opt("--limit", len(prompts))]
    done = bad = toks = 0
    with open(path, "w") as out, cf.ThreadPoolExecutor(workers) as ex:
        for row in ex.map(lambda a: one(url, model, *a), enumerate(prompts)):
            out.write(json.dumps(row) + "\n"); out.flush()
            done += 1; bad += "error" in row
            toks += (row.get("usage") or {}).get("total_tokens", 0)
            if done % 25 == 0:
                print(f"{done}/{len(prompts)} done, {bad} failed, {toks} tokens", flush=True)
    print(f"{done} conversations, {bad} failed, {toks} tokens -> {path}")


if __name__ == "__main__":
    main()
