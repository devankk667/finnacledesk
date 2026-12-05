# Execution Plan — Module 1: `call_gemini()`

## Files to change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)`.

**Why:** This is the only empty piece. Everything else already works.

**Approach:**
- Create a private helper function `_call_once(client, message_text, system_instruction)` that makes a single Gemini API call and returns the response.
- Decorate `_call_once` with `@retry` from tenacity (configured for 3 attempts max, exponential backoff with multiplier=1, min=1, max=4 seconds).
- In the main `call_gemini()` body:
  1. Record the start time.
  2. Create the Gemini client with the API key from the environment.
  3. Call `_call_once()` inside a try/except block.
  4. If successful, extract the reply text (or "" if missing), the three token counts from `usage_metadata`, and calculate duration.
  5. Return a dict with `reply`, `usage_metadata`, and `duration`.
  6. If `_call_once()` exhausts all retries, tenacity raises `RetryError`; catch it and raise `GeminiAPIError` with a message like "Gemini API unavailable after 3 attempts."

**Lines of code:** Approximately 25-30 lines (the helper function, the retry decorator, and the main function body).

## Tests to write

No new test files needed. The existing `tests/test_module1.py` has 7 tests that cover all requirements:
- `test_it_returns_the_answer` — verifies the reply is returned
- `test_it_returns_the_real_token_counts` — verifies token counts are accurate
- `test_it_sends_the_question_and_the_instruction` — verifies correct API call structure
- `test_it_reports_how_long_the_call_took` — verifies duration is present
- `test_a_failure_is_retried` — verifies retry on single failure
- `test_it_gives_up_after_three_attempts` — verifies exactly 3 attempts before giving up
- `test_live_gemini_answers` — verifies real API works (skipped unless `RUN_LIVE=1`)

These tests are locked and must not be changed.

## What I will NOT do

1. **Not changing any other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `pyproject.toml`, `tests/test_module1.py`, and the `ui/` folder stay exactly as they are.

2. **Not adding logging for the API key:** The key is used directly in the client constructor and never logged or printed.

3. **Not adding new dependencies:** All required libraries (tenacity, google-genai, langsmith, python-dotenv) are already in `pyproject.toml`.

4. **Not touching the `@traceable` decorator:** It stays on the line above `def call_gemini()` exactly as given.

5. **Not estimating token counts:** If `usage_metadata` is missing or incomplete, the code will raise an `AttributeError` (fail fast) rather than return made-up numbers.

## Order of work

1. Write the `_call_once()` helper function with the `@retry` decorator.
2. Write the main `call_gemini()` body that calls the helper, measures time, and handles errors.
3. Run `uv run pytest tests/test_module1.py` to verify all tests pass.
4. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real API.
5. Run `uv run check.py` to verify all 7 checks pass.
