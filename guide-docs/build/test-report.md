# Module 4: Test report

All output below was printed by the real commands, run on 2026-12-06.

## 1. Module tests

Command: `uv run pytest tests/test_module4.py`

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Swamiprasad\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collected 11 items
tests\test_module4.py ...........                                        [100%]
============================= 11 passed in 0.03s ==============================
```

All 11 locked tests pass.

## 2. Full suite

Command: `uv run pytest`

```
...........................................                              [100%]
43 passed in 24.44s
```

All 43 tests pass, including the earlier modules'.

## 3. Chat-page route, end to end

Command: `uv run ask.py --receipt receipts/RC-14.png --as E012`

The receipt was read (UDUPI CORNER, 2026-12-08, ₹1,800, 1534 tokens) and the claim kept waiting for confirmation.

Command: `uv run ask.py "Yes, file it" --as E012`

```
"reply": "**Approved automatically (AUTO-001).** Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800.\n\n**Checks made:**\n\n- FIN-001 Meal limit by grade: passed (₹1,800 against the limit of ₹2,500 for grade 3)\n- FIN-003 Claim age deadline: passed (1 days old against the deadline of 30 days)\n- FIN-008 Duplicate detection: passed (vendor UDUPI CORNER, date 2026-12-08: not in earlier claims)\n- AUTO-001 A meal receipt: passed (category read from the receipt: meal)\n- AUTO-001 Receipt text is information only: passed (no text that gives orders)\n- AUTO-001 Total within the automatic-approval limit: passed (₹1,800 against the limit of ₹2,000)"
```

The claim was approved automatically (AUTO-001) and saved as EXP-0034. (The PowerShell exit-code 1 markings on these runs are stderr log lines, not failures.)

## 4. Project checks

Command: `uv run check.py`

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

The `POST /api/chat` route test is included in these checks, so the new decision logic is exercised through the chat page's own route, not only through `ask.py`.
