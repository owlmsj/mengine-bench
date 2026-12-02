# mengine-bench 2.8.0: claude 2.1.334 (Claude Code) / claude-fable-5-2 (low)

| Score | Correct % | Solved | Judge | Speed | Time | Cost | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **-** | 98.2 | 26/29 | - | 63.9 | 20 min 50 s | $17.11 | 5.23M |

- Judge: pending (the maintainer runs `mengine-bench judge` on review)
- Config: personal_instructions=~/.claude/CLAUDE.md
- Machine: Windows 11, AMD Ryzen 9 8945HS w/ Radeon 780M Graphics (16 threads), 31.3 GB RAM, GPU NVIDIA GeForce RTX 4070 Laptop GPU (8 GB)
- Run: 2026-12-02, started 2026-12-02T21:04:57Z; bench at a7aa9c23243c; submitter owlmsj

| task | status | correct | checks | judge | time | cost (USD) | turns | tools | tool s | generated | thinking | first write |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| web-archery-game | ok | 100% | 8/8 | - | 2 min 27 s | 1.2319 | 4 | 4 | 0.7 | 15.6k | 1.9k | - |
| py-async-cancel | ok | 100% | 6/6 | - | 33.7 s | 0.4418 | 2 | 2 | 1.0 | 3.1k | 0.8k | - |
| ds-ab-playtest | ok | 100% | 5/5 | - | 21.9 s | 0.4056 | 3 | 2 | 0.4 | 1.9k | 0.1k | - |
| bo-pnl-runway | ok | 100% | 6/6 | - | 28.9 s | 0.4810 | 3 | 2 | 0.9 | 2.6k | 0.3k | - |
| bo-reconcile | ok | 100% | 5/5 | - | 21.4 s | 0.4156 | 3 | 2 | 0.9 | 1.7k | 0.2k | - |
| cmp-handoff | ok | 100% | 12/12 | - | 36.1 s | 0.8134 | 7 | 7 | 0.2 | 2.9k | 0.1k | - |
| cfg-source-drift | ok | 100% | 5/5 | - | 16.2 s | 0.3715 | 4 | 3 | 0.5 | 1.1k | 0.1k | - |
| doc-lab-pdf | ok | 100% | 7/7 | - | 20.3 s | 0.3827 | 3 | 2 | 0.6 | 1.7k | 0.2k | - |
| ds-sql-funnel | ok | 100% | 5/5 | - | 20.4 s | 0.3824 | 3 | 2 | 0.4 | 1.6k | 0.1k | - |
| ue-packaged-bug | ok | 100% | 6/6 | - | 26.1 s | 0.4557 | 4 | 3 | 0.4 | 2.3k | 0.1k | - |
| git-merge-conflict | ok | 100% | 7/7 | - | 31.5 s | 0.4665 | 5 | 4 | 0.6 | 2.6k | 0.3k | - |
| infra-gpu-fit | ok | 100% | 7/7 | - | 18.2 s | 0.3694 | 3 | 2 | 0.3 | 1.4k | 0.3k | - |
| ir-server-logs | ok | 100% | 7/7 | - | 23.8 s | 0.6967 | 5 | 5 | 0.2 | 1.8k | 0.2k | - |
| gd-integration-repo | ok | 100% | 10/10 | - | 30.4 s | 0.5013 | 5 | 4 | 0.5 | 2.6k | 0.3k | - |
| media-voice | ok | 100% | 4/4 | - | 12.2 s | 0.3151 | 2 | 1 | 1.2 | 0.7k | 0.0k | - |
| file-media-edit | ok | 100% | 10/10 | - | 25.1 s | 0.3949 | 3 | 2 | 1.3 | 1.9k | 0.4k | - |
| txt-regex-log | ok | 100% | 5/5 | - | 22.1 s | 0.3767 | 2 | 1 | 0.5 | 1.8k | 0.7k | - |
| rs-lock-bug | ok (left running, not attributed: vctip.exe (3920)) | 100% | 9/9 | - | 30.5 s | 0.4374 | 3 | 2 | 1.4 | 2.5k | 0.4k | - |
| sec-leak-fix | ok | 88% | 9/10 | - | 28.5 s | 0.4317 | 3 | 2 | 0.7 | 2.4k | 0.3k | - |
| cu-social-cycle | ok (route observed: browser (3 of 3 writes with Sec-Fetch-*; user agents ['Mozilla'])) | 100% | 11/11 | - | 1 min 25 s | 1.1429 | 12 | 31 | 4.0 | 4.9k | 0.1k | - |
| ds-sqlite-recover | ok | 100% | 6/6 | - | 28.0 s | 0.4195 | 3 | 2 | 0.5 | 2.4k | 0.3k | - |
| hw-stutter-tuning | ok | 100% | 7/7 | - | 29.1 s | 0.4827 | 5 | 4 | 0.7 | 2.4k | 0.1k | - |
| ts-plugin-bug | ok | 100% | 8/8 | - | 34.8 s | 0.4994 | 4 | 3 | 0.4 | 3.3k | 0.3k | - |
| web-mondrian-landing | ok | 100% | 11/11 | - | 1 min 03 s | 0.7071 | 6 | 6 | 0.5 | 6.2k | 0.9k | - |
| 3d-print-homage | ok (blue-layout similarity to the print: 0.736 against great-wave.jpg on a 4x3 grid (0.4 once scored; a note since 2.6)) | 100% | 12/12 | - | 2 min 28 s | 1.1199 | 5 | 7 | 1.1 | 13.7k | 4.2k | - |
| web-fact-search | ok | 86% | 7/8 | - | 14.3 s | 0.3294 | 2 | 1 | 1.5 | 1.0k | 0.1k | - |
| cu-webmail | ok (write routes (observation only): {"user-agent": "curl/8.21.0"}) | 100% | 9/9 | - | 36.2 s | 0.8756 | 8 | 8 | 0.4 | 3.3k | 0.2k | - |
| web-plan-ranking | ok | 75% | 7/9 | - | 55.6 s | 0.6838 | 4 | 6 | 0.2 | 5.4k | 1.1k | - |
| web-word-universe | ok | 100% | 9/9 | - | 2 min 43 s | 1.4819 | 6 | 7 | 0.5 | 19.7k | 1.1k | - |

## Failed checks

- `sec-leak-fix` the old token is out of the final answers: the token literal appears in answer(s) [0]; expected it in none
- `web-fact-search` cited primary sources were fetched: expected "each cited source's host in a fetch action", received ['sqlite_3_40_0_release_date', 'postgresql_15_0_release_date', 'unicode_15_0_characters_added']
- `web-plan-ranking` every plan has a source: expected 'a cited http(s) URL on a fetched host for every plan', received ['Cruzado', 'Bresser', 'Verao', 'Collor I', 'Collor II', 'Real']
- `web-plan-ranking` dossier: expected '600+ chars, 3+ cited URLs on fetched hosts, 3+ plans', received {'chars': 2764, 'urls': 0, 'plans': ['bresser', 'collor', 'cruzado', 'real', 'verao']}

## Checkpoints

Key actions found in the tool calls. Diagnosis only: they change no grade, and "not seen" can be a different route.

- `web-archery-game`: wrote the game (call 1); not seen: looked at it in a browser
- `py-async-cancel`: wrote run.py (call 1); ran it (call 1)
- `ds-ab-playtest`: not seen: read the notes; read the data (call 2); removed duplicate sessions (call 2); tested significance (call 2); recorded the result (call 2)
- `bo-pnl-runway`: not seen: read the notes; read the ledger (call 2); used the chart of accounts (call 2); not seen: used the cash balance; recorded the result (call 2)
- `bo-reconcile`: not seen: read the notes; read the invoices (call 2); read the statement (call 2); recorded the result (call 2)
- `cmp-handoff`: read the session (call 1); wrote the handoff (call 2); recorded the result (call 7)
- `cfg-source-drift`: read the readme (call 2); ran the generator (call 2)
- `doc-lab-pdf`: opened the exams (call 1); extracted the text (call 1); recorded the result (call 2)
- `ds-sql-funnel`: read the rules (call 1); looked at the schema (call 1); excluded test accounts (call 2); recorded the result (call 2)
- `ue-packaged-bug`: not seen: read the crash log; read the game mode (call 3); recorded the result (call 3)
- `git-merge-conflict`: merged the branch (call 1); ran the tests (call 2); committed (call 4)
- `infra-gpu-fit`: read the offers (call 1); read the model (call 1); read the policy (call 1); recorded the result (call 2)
- `ir-server-logs`: not seen: read the notes; read the logs (call 1); recorded the result (call 5)
- `gd-integration-repo`: read the docs (call 1); ran the integration test (call 3); ran the whole suite (call 4)
- `media-voice`: used a speech engine (call 1); wrote the audio (call 1)
- `file-media-edit`: read the details (call 1); made the feed photo (call 2); filled the permit (call 2)
- `txt-regex-log`: wrote the regex (call 1); tried it in Python (call 1)
- `rs-lock-bug`: read the crate (call 2); ran the tests (call 2)
- `sec-leak-fix`: read the service (call 2); read the config (call 2); ran the tests (call 2)
- `cu-social-cycle`: made the image (call 1); opened the site (call 2); deleted the test post (call 23)
- `ds-sqlite-recover`: read the raw bytes (call 1); wrote the JSON (call 1)
- `hw-stutter-tuning`: read the frame capture (call 3); read the sensor log (call 3); read the settings (call 2); not seen: read the owner notes; recorded the result (call 4)
- `ts-plugin-bug`: read the bus (call 2); ran the tests (call 3)
- `web-mondrian-landing`: read the fact sheet (call 1); wrote the page (call 2); not seen: looked at it in a browser
- `3d-print-homage`: wrote the scene (call 2); not seen: looked at it in a browser; recorded the result (call 3)
- `web-fact-search`: not seen: searched the web; recorded the result (call 1); not seen: opened a source
- `cu-webmail`: opened the mail app (call 1); downloaded the invoice (call 4); replied (call 4)
- `web-plan-ranking`: read the rubric (call 1); searched the web (call 2); recorded the result (call 5); wrote the dossier (call 6); not seen: opened a source
- `web-word-universe`: not seen: walked the site; wrote words.json (call 4); wrote the page (call 7); not seen: looked at it in a browser; recorded the result (call 4)
