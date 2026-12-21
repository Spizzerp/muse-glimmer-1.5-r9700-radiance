#!/usr/bin/env python3
"""Tool-call behaviour probe: 12 requests (6 questions x 2 reasoning efforts, fixed seeds), classified from the raw
reply text so it works with or without the recipient-less parser patch.
usage: toolprobe.py URL [--model glimmer]"""
import json, sys, urllib.request, collections
U = sys.argv[1].rstrip("/") + "/v1/chat/completions"
tools = [{"type": "function", "function": {"name": "get_weather", "description": "Current weather for a city", "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}},
         {"type": "function", "function": {"name": "read_file", "description": "Read a file from disk", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
         {"type": "function", "function": {"name": "run_shell", "description": "Run a shell command and return its output", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}]
qs = ["What is the weather in Lisbon right now?", "Read /etc/hostname and tell me what it says.",
      "Compare the weather in Oslo and in Rome.", "How many lines does /var/log/pacman.log have?",
      "Is it raining in Tokyo?", "Show me the first lines of ./README.md and say what the project is."]
tally = collections.Counter()
for qi, q in enumerate(qs):
    for eff in ("low", "high"):
        body = {"model": "glimmer", "messages": [{"role": "user", "content": q}], "max_tokens": 500, "tools": tools, "seed": 3 + qi, "reasoning_effort": eff}
        r = json.loads(urllib.request.urlopen(urllib.request.Request(U, json.dumps(body).encode(), {"content-type": "application/json"}), timeout=600).read())
        c = r["choices"][0]; m = c["message"]
        raw = (m.get("reasoning_content") or "") + "\n" + (m.get("content") or "")
        ncalls = len(m.get("tool_calls") or []) or raw.count("<atem:invoke ")
        kind = "loop" if c["finish_reason"] == "length" else "call" if ncalls else "no-call"
        tally[kind] += 1
        print(f"{eff:4} {kind:7} calls={ncalls} parsed={len(m.get('tool_calls') or [])} finish={c['finish_reason']:10} content={(m.get('content') or '')[:70]!r}")
print(dict(tally))
