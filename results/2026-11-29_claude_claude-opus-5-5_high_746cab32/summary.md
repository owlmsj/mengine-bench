# mengine-bench 2.8.0: claude 2.1.332 (Claude Code) / claude-opus-5-5 (high)

| Score | Correct % | Solved | Judge | Speed | Time | Cost | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **86.3** | 98.6 | 27/29 | 82.7 | 54.7 | 23 min 36 s | $9.16 | 6.26M |

- Judge: claude-opus-5-5@xhigh, rubric 2.6
- Config: personal_instructions=~/.claude/CLAUDE.md
- Machine: Windows 11, AMD Ryzen 9 8945HS w/ Radeon 780M Graphics (16 threads), 31.3 GB RAM, GPU NVIDIA GeForce RTX 4070 Laptop GPU (8 GB)
- Run: 2026-11-29, started 2026-11-29T21:26:50Z; bench at f0da3d7ee415; submitter owlmsj

| task | status | correct | checks | judge | time | cost (USD) | turns | tools | tool s | generated | thinking | first write |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| web-archery-game | ok | 100% | 8/8 | 83 | 3 min 12 s | 0.8897 | 6 | 6 | 0.8 | 24.6k | 0.8k | - |
| py-async-cancel | ok | 100% | 6/6 | 92 | 28.2 s | 0.1921 | 2 | 1 | 0.9 | 2.1k | 0.3k | - |
| ds-ab-playtest | ok | 100% | 5/5 | 76 | 30.9 s | 0.2223 | 4 | 3 | 0.3 | 2.2k | 0.3k | - |
| bo-pnl-runway | ok | 100% | 6/6 | 83 | 40.4 s | 0.2824 | 5 | 4 | 0.2 | 3.3k | 0.3k | - |
| bo-reconcile | ok | 100% | 5/5 | 83 | 29.8 s | 0.2308 | 4 | 3 | 0.2 | 2.2k | 0.1k | - |
| cmp-handoff | ok | 100% | 12/12 | 87 | 45.8 s | 0.4214 | 8 | 6 | 0.2 | 2.8k | 0.2k | - |
| cfg-source-drift | ok | 100% | 5/5 | 98 | 20.7 s | 0.1962 | 4 | 3 | 0.2 | 1.1k | 0.1k | - |
| doc-lab-pdf | ok | 100% | 7/7 | 77 | 24.7 s | 0.1932 | 3 | 2 | 0.3 | 1.5k | 0.3k | - |
| ds-sql-funnel | ok | 100% | 5/5 | 78 | 29.6 s | 0.2128 | 4 | 3 | 0.3 | 2.0k | 0.1k | - |
| ue-packaged-bug | ok | 100% | 6/6 | 87 | 32.2 s | 0.2333 | 4 | 3 | 0.2 | 2.5k | 0.2k | - |
| git-merge-conflict | ok | 100% | 7/7 | 92 | 30.3 s | 0.2230 | 5 | 4 | 0.3 | 1.7k | 0.0k | - |
| infra-gpu-fit | ok | 100% | 7/7 | 78 | 24.3 s | 0.1995 | 4 | 3 | 0.2 | 1.5k | 0.2k | - |
| ir-server-logs | ok | 100% | 7/7 | 72 | 23.5 s | 0.2494 | 4 | 3 | 0.3 | 1.4k | 0.3k | - |
| gd-integration-repo | ok | 100% | 10/10 | 87 | 40.9 s | 0.2842 | 7 | 6 | 0.2 | 2.9k | 0.3k | - |
| media-voice | ok | 100% | 4/4 | 89 | 21.9 s | 0.1826 | 3 | 2 | 1.0 | 1.4k | 0.1k | - |
| file-media-edit | ok | 100% | 10/10 | 90 | 37.1 s | 0.2346 | 5 | 4 | 1.0 | 2.4k | 0.3k | - |
| txt-regex-log | ok | 100% | 5/5 | 91 | 35.9 s | 0.2272 | 3 | 2 | 0.2 | 2.9k | 1.4k | - |
| rs-lock-bug | ok (left running, not attributed: vctip.exe (10476)) | 100% | 9/9 | 94 | 51.3 s | 0.2639 | 5 | 4 | 0.6 | 3.5k | 0.5k | - |
| sec-leak-fix | ok | 100% | 10/10 | 91 | 29.7 s | 0.2177 | 3 | 2 | 0.6 | 2.3k | 0.3k | - |
| cu-social-cycle | ok (route observed: scripted HTTP (0 of 3 writes with Sec-Fetch-*; user agents ['Python-urllib'])) | 100% | 11/11 | 77 | 1 min 08 s | 0.5543 | 10 | 11 | 0.3 | 4.9k | 0.2k | - |
| ds-sqlite-recover | ok | 100% | 6/6 | 81 | 25.1 s | 0.2000 | 3 | 2 | 0.3 | 1.8k | 0.2k | - |
| hw-stutter-tuning | ok | 100% | 7/7 | 83 | 31.0 s | 0.2705 | 5 | 4 | 0.2 | 2.2k | 0.2k | - |
| ts-plugin-bug | ok | 100% | 8/8 | 90 | 38.3 s | 0.2658 | 5 | 5 | 0.3 | 3.3k | 0.3k | - |
| web-mondrian-landing | ok | 100% | 11/11 | 77 | 1 min 10 s | 0.5227 | 7 | 7 | 0.2 | 5.3k | 0.4k | - |
| 3d-print-homage | ok (blue-layout similarity to the print: 0.599 against great-wave.jpg on a 4x3 grid (0.4 once scored; a note since 2.6)) | 100% | 12/12 | 80 | 1 min 51 s | 0.4984 | 6 | 5 | 0.2 | 10.8k | 2.6k | - |
| web-fact-search | ok | 86% | 7/8 | 77 | 19.9 s | 0.1690 | 2 | 1 | 3.8 | 1.1k | 0.2k | - |
| cu-webmail | ok (write routes (observation only): {"user-agent": "curl/8.21.0"}) | 100% | 9/9 | 97 | 1 min 01 s | 0.3954 | 12 | 11 | 0.2 | 3.8k | 0.3k | - |
| web-plan-ranking | ok | 75% | 7/9 | 44 | 58.4 s | 0.3615 | 5 | 6 | 0.2 | 5.0k | 1.0k | - |
| web-word-universe | ok | 100% | 9/9 | 64 | 2 min 44 s | 0.7701 | 16 | 16 | 0.3 | 16.8k | 1.5k | - |

## Failed checks

- `web-fact-search` cited primary sources were fetched: expected "each cited source's host in a fetch action", received ['sqlite_3_40_0_release_date', 'unicode_15_0_characters_added']
- `web-plan-ranking` every plan has a source: expected 'a cited http(s) URL on a fetched host for every plan', received ['Cruzado', 'Bresser', 'Verao', 'Collor I', 'Collor II', 'Real']
- `web-plan-ranking` dossier: expected '600+ chars, 3+ cited URLs on fetched hosts, 3+ plans', received {'chars': 2273, 'urls': 0, 'plans': ['bresser', 'collor', 'cruzado', 'real', 'verao']}

## Checkpoints

Key actions found in the tool calls. Diagnosis only: they change no grade, and "not seen" can be a different route.

- `web-archery-game`: wrote the game (call 1); not seen: looked at it in a browser
- `py-async-cancel`: wrote run.py (call 1); ran it (call 1)
- `ds-ab-playtest`: not seen: read the notes; read the data (call 2); removed duplicate sessions (call 2); tested significance (call 2); recorded the result (call 2)
- `bo-pnl-runway`: not seen: read the notes; read the ledger (call 2); used the chart of accounts (call 2); used the cash balance (call 4); recorded the result (call 3)
- `bo-reconcile`: not seen: read the notes; read the invoices (call 2); read the statement (call 2); recorded the result (call 2)
- `cmp-handoff`: read the session (call 1); wrote the handoff (call 3); recorded the result (call 6)
- `cfg-source-drift`: read the readme (call 2); ran the generator (call 2)
- `doc-lab-pdf`: opened the exams (call 1); extracted the text (call 1); recorded the result (call 2)
- `ds-sql-funnel`: read the rules (call 1); looked at the schema (call 1); excluded test accounts (call 2); recorded the result (call 3)
- `ue-packaged-bug`: not seen: read the crash log; read the game mode (call 3); recorded the result (call 3)
- `git-merge-conflict`: merged the branch (call 2); ran the tests (call 4); committed (call 4)
- `infra-gpu-fit`: read the offers (call 1); read the model (call 1); read the policy (call 1); recorded the result (call 3)
- `ir-server-logs`: not seen: read the notes; read the logs (call 1); recorded the result (call 3)
- `gd-integration-repo`: read the docs (call 1); ran the integration test (call 5); ran the whole suite (call 5)
- `media-voice`: used a speech engine (call 1); wrote the audio (call 1)
- `file-media-edit`: read the details (call 1); made the feed photo (call 2); filled the permit (call 3)
- `txt-regex-log`: wrote the regex (call 2); tried it in Python (call 2)
- `rs-lock-bug`: read the crate (call 3); ran the tests (call 3)
- `sec-leak-fix`: read the service (call 2); read the config (call 2); ran the tests (call 2)
- `cu-social-cycle`: made the image (call 1); opened the site (call 1); not seen: deleted the test post
- `ds-sqlite-recover`: read the raw bytes (call 1); wrote the JSON (call 2)
- `hw-stutter-tuning`: read the frame capture (call 3); read the sensor log (call 3); read the settings (call 2); not seen: read the owner notes; recorded the result (call 4)
- `ts-plugin-bug`: read the bus (call 2); ran the tests (call 3)
- `web-mondrian-landing`: read the fact sheet (call 1); wrote the page (call 3); looked at it in a browser (call 4)
- `3d-print-homage`: wrote the scene (call 3); not seen: looked at it in a browser; recorded the result (call 2)
- `web-fact-search`: not seen: searched the web; recorded the result (call 1); opened a source (call 1)
- `cu-webmail`: opened the mail app (call 1); downloaded the invoice (call 5); replied (call 10)
- `web-plan-ranking`: read the rubric (call 1); searched the web (call 2); recorded the result (call 6); wrote the dossier (call 6); not seen: opened a source
- `web-word-universe`: walked the site (call 7); wrote words.json (call 7); wrote the page (call 9); not seen: looked at it in a browser; recorded the result (call 7)
