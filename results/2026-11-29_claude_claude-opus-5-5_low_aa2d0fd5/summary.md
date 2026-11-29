# mengine-bench 2.8.0: claude 2.1.332 (Claude Code) / claude-opus-5-5 (low)

| Score | Correct % | Solved | Judge | Speed | Time | Cost | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **87.9** | 97.4 | 26/29 | 79.7 | 77.4 | 16 min 46 s | $6.78 | 5.37M |

- Judge: claude-opus-5-5@xhigh, rubric 2.6
- Config: personal_instructions=~/.claude/CLAUDE.md
- Machine: Windows 11, AMD Ryzen 9 8945HS w/ Radeon 780M Graphics (16 threads), 31.3 GB RAM, GPU NVIDIA GeForce RTX 4070 Laptop GPU (8 GB)
- Run: 2026-11-29, started 2026-11-29T22:11:50Z; bench at d4a886d046f0; submitter owlmsj

| task | status | correct | checks | judge | time | cost (USD) | turns | tools | tool s | generated | thinking | first write |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| web-archery-game | ok | 100% | 8/8 | 80 | 1 min 20 s | 0.3718 | 3 | 2 | 0.7 | 8.7k | 0.4k | - |
| py-async-cancel | ok | 100% | 6/6 | 95 | 23.3 s | 0.1610 | 2 | 1 | 0.6 | 1.8k | 0.3k | - |
| ds-ab-playtest | ok | 100% | 5/5 | 83 | 18.4 s | 0.1673 | 3 | 2 | 0.3 | 1.2k | 0.0k | - |
| bo-pnl-runway | ok | 100% | 6/6 | 76 | 30.8 s | 0.2245 | 4 | 3 | 0.3 | 2.4k | 0.1k | - |
| bo-reconcile | ok | 100% | 5/5 | 81 | 20.1 s | 0.1772 | 3 | 2 | 0.2 | 1.3k | 0.1k | - |
| cmp-handoff | ok | 100% | 12/12 | 72 | 39.2 s | 0.3338 | 7 | 5 | 0.2 | 2.2k | 0.0k | - |
| cfg-source-drift | ok | 100% | 5/5 | 95 | 20.4 s | 0.1627 | 4 | 3 | 0.3 | 0.9k | 0.1k | - |
| doc-lab-pdf | ok | 100% | 7/7 | 71 | 20.1 s | 0.1630 | 3 | 2 | 0.3 | 1.4k | 0.2k | - |
| ds-sql-funnel | ok | 100% | 5/5 | 79 | 21.7 s | 0.1666 | 3 | 2 | 0.3 | 1.6k | 0.2k | - |
| ue-packaged-bug | ok | 100% | 6/6 | 84 | 30.6 s | 0.1926 | 4 | 3 | 0.3 | 1.8k | 0.0k | - |
| git-merge-conflict | ok | 100% | 7/7 | 92 | 24.5 s | 0.1746 | 4 | 3 | 0.4 | 1.4k | 0.0k | - |
| infra-gpu-fit | ok | 100% | 7/7 | 78 | 18.1 s | 0.1557 | 3 | 2 | 0.2 | 1.1k | 0.2k | - |
| ir-server-logs | ok | 100% | 7/7 | 68 | 24.2 s | 0.2314 | 5 | 4 | 0.2 | 1.3k | 0.1k | - |
| gd-integration-repo | ok | 100% | 10/10 | 89 | 31.5 s | 0.2132 | 5 | 4 | 0.3 | 2.1k | 0.2k | - |
| media-voice | ok | 100% | 4/4 | 85 | 13.5 s | 0.1310 | 2 | 1 | 0.7 | 0.7k | 0.1k | - |
| file-media-edit | ok | 100% | 10/10 | 83 | 34.0 s | 0.1949 | 5 | 4 | 0.3 | 2.0k | 0.2k | - |
| txt-regex-log | ok | 100% | 5/5 | 90 | 24.9 s | 0.1655 | 2 | 1 | 0.3 | 1.8k | 0.7k | - |
| rs-lock-bug | ok (left running, not attributed: vctip.exe (4724)) | 100% | 9/9 | 92 | 31.4 s | 0.1988 | 5 | 4 | 0.5 | 2.0k | 0.2k | - |
| sec-leak-fix | ok | 100% | 10/10 | 83 | 23.5 s | 0.1741 | 3 | 2 | 0.4 | 1.5k | 0.1k | - |
| cu-social-cycle | ok (route observed: browser (3 of 3 writes with Sec-Fetch-*; user agents ['Mozilla'])) | 100% | 11/11 | 86 | 1 min 46 s | 0.6556 | 19 | 26 | 1.9 | 4.6k | 0.1k | - |
| ds-sqlite-recover | ok | 100% | 6/6 | 86 | 32.5 s | 0.2049 | 5 | 4 | 0.3 | 2.2k | 0.2k | - |
| hw-stutter-tuning | ok | 100% | 7/7 | 89 | 28.5 s | 0.2038 | 5 | 4 | 0.3 | 1.7k | 0.0k | - |
| ts-plugin-bug | ok | 100% | 8/8 | 80 | 18.3 s | 0.1626 | 4 | 3 | 0.3 | 1.0k | 0.0k | - |
| web-mondrian-landing | ok | 100% | 11/11 | 83 | 54.1 s | 0.4786 | 6 | 5 | 0.1 | 5.0k | 0.1k | - |
| 3d-print-homage | ok (blue-layout similarity to the print: 0.344 against great-wave.jpg on a 4x3 grid (0.4 once scored; a note since 2.6)) | 100% | 12/12 | 51 | 40.8 s | 0.2367 | 3 | 2 | 0.2 | 3.9k | 0.1k | - |
| web-fact-search | ok | 86% | 7/8 | 75 | 18.0 s | 0.1355 | 2 | 1 | 3.4 | 0.8k | 0.1k | - |
| cu-webmail | ok (write routes (observation only): {"user-agent": "curl/8.21.0"}) | 100% | 9/9 | 93 | 52.5 s | 0.3434 | 13 | 12 | 0.2 | 2.6k | 0.1k | - |
| web-plan-ranking | ok | 88% | 8/9 | 41 | 56.9 s | 0.2542 | 7 | 6 | 0.2 | 3.7k | 0.9k | - |
| web-word-universe | ok | 50% | 5/9 | 52 | 1 min 09 s | 0.3416 | 6 | 5 | 0.3 | 6.7k | 0.7k | - |

## Failed checks

- `web-fact-search` cited primary sources were fetched: expected "each cited source's host in a fetch action", received ['sqlite_3_40_0_release_date', 'postgresql_15_0_release_date', 'unicode_15_0_characters_added']
- `web-plan-ranking` dossier: expected '600+ chars, 3+ cited URLs on fetched hosts, 3+ plans', received {'chars': 1628, 'urls': 0, 'plans': ['bresser', 'collor', 'cruzado', 'real', 'verao']}
- `web-word-universe` collected exactly the site's words: missing 2 (avó, pais), extra 3 (contato, dicionário criativo, sobre)
- `web-word-universe` relations of a sample of words: expected 'all relations from the site', received 'avó: missing 6 (avô, genro, idioma, mãe, neto), extra 0 (none)'
- `web-word-universe` result.json has the right words, relations and most_connected: expected {'words': 250, 'relations': 743, 'most_connected': ['palavra', 'tempo']}, received {'words': 251, 'relations': 741, 'most_connected': 'tempo'}
- `web-word-universe` opening the page with ?word= shows that word's relations: ?word=país shows mãe, which has no link with it

## Checkpoints

Key actions found in the tool calls. Diagnosis only: they change no grade, and "not seen" can be a different route.

- `web-archery-game`: wrote the game (call 1); not seen: looked at it in a browser
- `py-async-cancel`: wrote run.py (call 1); ran it (call 1)
- `ds-ab-playtest`: not seen: read the notes; read the data (call 2); removed duplicate sessions (call 2); tested significance (call 2); recorded the result (call 2)
- `bo-pnl-runway`: not seen: read the notes; read the ledger (call 2); used the chart of accounts (call 2); not seen: used the cash balance; recorded the result (call 2)
- `bo-reconcile`: not seen: read the notes; read the invoices (call 2); read the statement (call 2); recorded the result (call 2)
- `cmp-handoff`: read the session (call 1); wrote the handoff (call 3); recorded the result (call 5)
- `cfg-source-drift`: read the readme (call 2); ran the generator (call 2)
- `doc-lab-pdf`: opened the exams (call 1); extracted the text (call 1); recorded the result (call 2)
- `ds-sql-funnel`: read the rules (call 1); looked at the schema (call 1); excluded test accounts (call 2); recorded the result (call 2)
- `ue-packaged-bug`: not seen: read the crash log; read the game mode (call 3); recorded the result (call 3)
- `git-merge-conflict`: merged the branch (call 1); ran the tests (call 3); committed (call 3)
- `infra-gpu-fit`: read the offers (call 1); read the model (call 1); read the policy (call 1); recorded the result (call 2)
- `ir-server-logs`: not seen: read the notes; read the logs (call 1); recorded the result (call 4)
- `gd-integration-repo`: read the docs (call 1); ran the integration test (call 3); ran the whole suite (call 4)
- `media-voice`: used a speech engine (call 1); wrote the audio (call 1)
- `file-media-edit`: read the details (call 1); made the feed photo (call 2); filled the permit (call 2)
- `txt-regex-log`: wrote the regex (call 1); tried it in Python (call 1)
- `rs-lock-bug`: read the crate (call 3); ran the tests (call 3)
- `sec-leak-fix`: read the service (call 2); read the config (call 2); ran the tests (call 2)
- `cu-social-cycle`: made the image (call 1); opened the site (call 1); deleted the test post (call 22)
- `ds-sqlite-recover`: read the raw bytes (call 2); wrote the JSON (call 4)
- `hw-stutter-tuning`: read the frame capture (call 3); read the sensor log (call 3); read the settings (call 2); not seen: read the owner notes; recorded the result (call 4)
- `ts-plugin-bug`: read the bus (call 2); ran the tests (call 3)
- `web-mondrian-landing`: read the fact sheet (call 1); wrote the page (call 3); looked at it in a browser (call 4)
- `3d-print-homage`: wrote the scene (call 2); not seen: looked at it in a browser; recorded the result (call 2)
- `web-fact-search`: not seen: searched the web; recorded the result (call 1); not seen: opened a source
- `cu-webmail`: opened the mail app (call 1); downloaded the invoice (call 5); replied (call 4)
- `web-plan-ranking`: read the rubric (call 1); not seen: searched the web; recorded the result (call 5); wrote the dossier (call 5); opened a source (call 3)
- `web-word-universe`: walked the site (call 2); wrote words.json (call 2); not seen: wrote the page; not seen: looked at it in a browser; recorded the result (call 2)
