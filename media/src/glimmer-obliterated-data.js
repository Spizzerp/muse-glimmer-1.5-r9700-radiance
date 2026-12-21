// Numbers for glimmer-obliterated.html (one build's capabilities, no comparison). One machine: Radeon AI PRO R9700, 32 GB,
// 21 Dec 2026. BetterBench 0.6.1, 20 passes, thinking as served (results/betterbench/rel-obl-think); the coding session
// is the chess build in results/chess-build.jsonl; memory from the server's start-up report.
window.CARD = {
 loop: 8,                                            // seconds; the picture at t = 0 and t = loop is the same
 "headline": [
  "106 tokens/s on BetterBench.",
  "197 tokens/s across four requests.",
  "One Radeon card, all local."
 ],
 "title": {
  "over": "Muse Glimmer 1.5 OBLITERATED",
  "under": "OBLITERATUS edit · radiance 2.11.0 with the DFlash-2 drafter",
  "hw": "Radeon AI PRO R9700 · 32 GB · one card · <b>fully local</b>"
 },
 "prefill": {
  "title": "Reading a new prompt",
  "sub": "tokens per second · nothing cached",
  "hero": "2,558",
  "unit": "tok/s",
  "at": "47K prompt",
  "max": 3600,
  "rows": [
   [
    "1.7K",
    2768
   ],
   [
    "6.0K",
    2883
   ],
   [
    "12K",
    2856
   ],
   [
    "24K",
    2762
   ],
   [
    "47K",
    2558
   ]
  ]
 },
 "ttft": {
  "title": "Time to first token",
  "sub": "short prompt · median of all categories",
  "hero": "175",
  "unit": "ms",
  "at": "to the first token",
  "label": "cold read of a whole new prompt, seconds",
  "max": 20.3,
  "cols": [
   [
    "1.7K",
    0.59
   ],
   [
    "6.0K",
    2.11
   ],
   [
    "12K",
    4.18
   ],
   [
    "24K",
    8.59
   ],
   [
    "47K",
    18.46
   ]
  ]
 },
 "card": {
  "title": "On the card",
  "sub": "memory in use, of 31.9 GiB",
  "hero": "6",
  "unit": "s",
  "at": "to load the model",
  "total": 31.86,
  "parts": [
   [
    "weights",
    18.7,
    "#d95926",
    ""
   ],
   [
    "cache",
    5.3,
    "#3987e5",
    "800K tokens"
   ],
   [
    "working space and spare",
    7.9,
    "#55544e",
    ""
   ]
  ],
  "note": "plus 2.5 GiB in system memory:<br>the token embedding and the vision tower"
 },
 "decode": {
  "title": "Writing: tokens per second",
  "sub": "BetterBench 0.6.1 · by category · median of 20 passes · thinking as served",
  "max": 170,
  "hero": "106",
  "unit": "tok/s",
  "at": "weighted across categories",
  "cols": [
   [
    "Math",
    "",
    149
   ],
   [
    "JSON",
    "",
    148
   ],
   [
    "File edit",
    "",
    135
   ],
   [
    "Summary",
    "",
    126
   ],
   [
    "Code",
    "",
    111
   ],
   [
    "Reasoning",
    "",
    76
   ],
   [
    "Chat",
    "",
    74
   ],
   [
    "Prose",
    "",
    61
   ]
  ]
 },
 "kinds": {
  "title": "Requests at once",
  "sub": "BetterBench · tokens per second in total",
  "hero": "197",
  "unit": "tok/s",
  "at": "with 4 at once",
  "max": 220,
  "rows": [
   [
    "1 request",
    96
   ],
   [
    "2 requests",
    152
   ],
   [
    "4 requests",
    197
   ]
  ]
 },
 "session": {
  "title": "A real coding session",
  "sub": "chess build through a coding agent · five stages",
  "hero": "120",
  "of": "of 159",
  "at": "hidden tests",
  "stats": [
   [
    "130",
    "tok/s",
    "across the session"
   ],
   [
    "20.3",
    "min",
    "start to finish"
   ]
  ]
 },
 "table": {
  "title": "The build",
  "rows": [
   [
    "Engine",
    "radiance 2.11.0 · two open pull requests · two patches of ours"
   ],
   [
    "Weights",
    "4-bit · the 88 edited weights calibrated here"
   ],
   [
    "Drafting",
    "DFlash-2 by Meta at 4 bits · 16 tokens a step"
   ],
   [
    "Context",
    "200K tokens a conversation · 800K cached in all"
   ],
   [
    "At once",
    "4 conversations"
   ],
   [
    "Thinking",
    "on, as the model ships"
   ],
   [
    "Input",
    "text and images · tool calls"
   ]
  ]
 },
 "foot": {
  "lines": [
   "codeberg.org/StillDeadcode/radiance",
   "github.com/GGZ14/BetterBench"
  ],
  "note": "Unofficial · one machine · 21 Dec 2026"
 }
};
