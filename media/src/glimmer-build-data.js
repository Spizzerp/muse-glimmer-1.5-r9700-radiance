// Numbers for glimmer-build.html (one build's capabilities, no comparison). One machine: Radeon AI PRO R9700, 32 GB,
// 21 Dec 2026. BetterBench 0.6.1, 20 passes, thinking as served (results/betterbench/rel-final-think); the coding session
// is the chess build in results/chess-build.jsonl; memory from the server's start-up report.
window.CARD = {
 loop: 8,                                            // seconds; the picture at t = 0 and t = loop is the same
 "headline": [
  "160 tokens/s on BetterBench.",
  "271 tokens/s across four requests.",
  "One Radeon card, all local."
 ],
 "title": {
  "over": "Muse Glimmer 1.5",
  "under": "30B dense model · radiance 2.11.0 with the DFlash-2 drafter",
  "hw": "Radeon AI PRO R9700 · 32 GB · one card · <b>fully local</b>"
 },
 "prefill": {
  "title": "Reading a new prompt",
  "sub": "tokens per second · nothing cached",
  "hero": "2,564",
  "unit": "tok/s",
  "at": "47K prompt",
  "max": 3600,
  "rows": [
   [
    "1.7K",
    2780
   ],
   [
    "6.1K",
    2890
   ],
   [
    "12K",
    2874
   ],
   [
    "24K",
    2770
   ],
   [
    "47K",
    2564
   ]
  ]
 },
 "ttft": {
  "title": "Time to first token",
  "sub": "short prompt · median of all categories",
  "hero": "167",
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
    "6.1K",
    2.1
   ],
   [
    "12K",
    4.17
   ],
   [
    "24K",
    8.57
   ],
   [
    "47K",
    18.41
   ]
  ]
 },
 "card": {
  "title": "On the card",
  "sub": "memory in use, of 31.9 GiB",
  "hero": "5",
  "unit": "s",
  "at": "to load the model",
  "total": 31.86,
  "parts": [
   [
    "weights",
    16.1,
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
    10.5,
    "#55544e",
    ""
   ]
  ],
  "note": "plus 2.5 GiB in system memory:<br>the token embedding and the vision tower"
 },
 "decode": {
  "title": "Writing: tokens per second",
  "sub": "BetterBench 0.6.1 · by category · median of 20 passes · thinking as served",
  "max": 270,
  "hero": "160",
  "unit": "tok/s",
  "at": "weighted across categories",
  "cols": [
   [
    "Summary",
    "",
    240
   ],
   [
    "Chat",
    "",
    219
   ],
   [
    "File edit",
    "",
    204
   ],
   [
    "JSON",
    "",
    193
   ],
   [
    "Math",
    "",
    182
   ],
   [
    "Code",
    "",
    142
   ],
   [
    "Reasoning",
    "",
    127
   ],
   [
    "Prose",
    "",
    121
   ]
  ]
 },
 "kinds": {
  "title": "Requests at once",
  "sub": "BetterBench · tokens per second in total",
  "hero": "271",
  "unit": "tok/s",
  "at": "with 4 at once",
  "max": 300,
  "rows": [
   [
    "1 request",
    140
   ],
   [
    "2 requests",
    218
   ],
   [
    "4 requests",
    271
   ]
  ]
 },
 "session": {
  "title": "A real coding session",
  "sub": "chess build through a coding agent · five stages",
  "hero": "159",
  "of": "of 159",
  "at": "hidden tests",
  "stats": [
   [
    "89",
    "tok/s",
    "across the session"
   ],
   [
    "19.0",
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
    "3-bit MLPs, 4-bit attention · calibrated here, on Danielkgr's file"
   ],
   [
    "Drafting",
    "DFlash-2 by Meta at 4 bits · block verification, 16 tokens a step"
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
