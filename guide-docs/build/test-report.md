# Test Report — Module 1: `call_gemini()`

## Implementation Summary
Implemented `call_gemini()` in `gemini_client.py` with:
- A private `_call_once()` helper function decorated with `@retry` for automatic retries
- Main function that creates the Gemini client, measures total duration, and handles errors
- Proper extraction of reply text and real token counts from `usage_metadata`
- Conversion of tenacity's `RetryError` to `GeminiAPIError` after 3 failed attempts

## Test Results

### 1. Unit Tests (tests/test_module1.py)
**Command:** `uv run pytest tests/test_module1.py`

**Result:** `6 passed, 1 skipped in 4.34s`

All 6 unit tests passed:
- `test_it_returns_the_answer` — Reply text is extracted correctly
- `test_it_returns_the_real_token_counts` — Token counts match usage_metadata exactly
- `test_it_sends_the_question_and_the_instruction` — API call structure is correct
- `test_it_reports_how_long_the_call_took` — Duration is recorded
- `test_a_failure_is_retried` — Single failure triggers retry and succeeds
- `test_it_gives_up_after_three_attempts` — After 3 failures, raises GeminiAPIError

The live test (`test_live_gemini_answers`) was skipped as expected (requires `RUN_LIVE=1`).

### 2. Real API Test (ask.py)
**Command:** `uv run python ask.py "What is FinnacleDesk?" --as E012`

**Result:** Success

**Reply received:** "FinnacleDesk is the FinWorks employee service desk assistant, designed to help you quickly find answers and support regarding HR, IT, and internal company procedures. How can I assist you today?"

**Usage section:**
```json
"usage": {
  "ai_calls": 1,
  "input_tokens": 44,
  "output_tokens": 38,
  "total_tokens": 82,
  "seconds": 1.81
}
```

All token counts are positive integers as required. The duration includes the full API call time.

### 3. Full System Check (check.py)
**Command:** `uv run python check.py`

**Result:** `7/7 checks passed`

All checks passed:
- **PASS:** All .env settings have values
- **PASS:** GET / returns the chat page
- **PASS:** GET /api/employees returns staff list
- **PASS:** POST /api/chat returns reply, steps, usage
- **PASS:** Gemini answers test question
- **PASS:** LangSmith tracing is configured
- **PASS:** handle() returns a reply

## Code Explanation

### Why two functions instead of one?
The retry logic lives in a separate `_call_once()` function because:
1. Tenacity's `@retry` decorator needs to wrap the actual API call
2. The outer function needs to measure total time (including retry waits) and convert errors
3. Stacking two decorators (`@traceable` and `@retry`) on the same function can confuse tracing tools

### How retries work
When `_call_once()` raises any `Exception`:
- Tenacity catches it and waits (1 second minimum, 4 seconds maximum, exponentially increasing)
- It tries again (up to 3 attempts total)
- If all 3 fail, tenacity raises `RetryError`
- The outer function catches `RetryError` and raises `GeminiAPIError` with a friendly message

### Why duration includes retry time
An operator looking at costs in LangSmith wants to know how long the user actually waited, not just the last successful attempt. So `start_time` is recorded before the first attempt, and `duration` is calculated after success or failure.

### Why token counts are never estimated
The code reads `response.usage_metadata.prompt_token_count` directly without a fallback. If the attribute is missing (which shouldn't happen in normal operation), Python raises `AttributeError` and the call fails visibly. This is correct: LangSmith calculates cost from these numbers, so returning `0` or `-1` would be worse than failing.

## Conclusion
All three success criteria are met:
1. ✓ `uv run pytest tests/test_module1.py` passes (6 passed, 1 skipped)
2. ✓ `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts
3. ✓ `uv run check.py` passes all 7 checks

The implementation is complete and ready for review.
