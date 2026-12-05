# Requirements — Module 1: `call_gemini()`

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send user questions to Google's Gemini API, get back answers with accurate token counts, and retry automatically when the API is temporarily unavailable.

## Functional Requirements

### FR1: Call Gemini with the correct parameters
The function creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY` (never hardcoded), sends the user's message text and system instruction, and uses the model name `MODEL_NAME` already defined in the file.

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the sent request includes the message text, the system instruction in a `GenerateContentConfig`, and the correct model name.

### FR2: Return the response text
The function returns a dict with key `reply` containing the text from Gemini's response. If the response has no text (e.g., safety filter blocked it), `reply` is an empty string `""`.

**Test:** `test_it_returns_the_answer` verifies that the reply field contains the expected text from the fake Gemini client.

### FR3: Return real token counts
The function reads three token counts from the response's `usage_metadata` attribute (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and returns them in a dict under key `usage_metadata` with keys `input_tokens`, `output_tokens`, `total_tokens`. These numbers must be exact — never estimated or invented — because LangSmith calculates cost from them.

**Test:** `test_it_returns_the_real_token_counts` verifies that the returned counts match the response's usage_metadata exactly: `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}`.

### FR4: Return call duration
The function measures how long the call took (including all retry attempts and wait time) and returns it as a float under key `duration`.

**Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a non-negative number.

### FR5: Retry on failure
If the Gemini API call fails (network error, rate limit, server overload), the function retries automatically. It makes at most 3 attempts total, waiting a little longer between each retry (exponential backoff: 1 second minimum, 4 seconds maximum, multiplier of 1). If all 3 attempts fail, it raises `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts."

**Test:** `test_a_failure_is_retried` checks that one failure is followed by a successful second attempt. `test_it_gives_up_after_three_attempts` verifies that after 3 consecutive failures, `GeminiAPIError` is raised and exactly 3 calls were made (not more).

## Guardrails

### G1: API key security
The API key is read from `os.getenv("GEMINI_API_KEY")` and never logged, printed, or written to any file. The key stays in `.env`.

**Enforcement:** The code uses `os.getenv()` to read the key directly into the client constructor. No logging statements that might expose the key are added.

**Test:** Manual inspection of the code (no test can prove a negative). The final key-check command (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) must print nothing when run on staged files at the Finish stage.

### G2: Preserve existing structure
The `@traceable` decorator, all imports, `MODEL_NAME`, and `GeminiAPIError` are given and must not be changed. Library versions in `pyproject.toml` stay as they are.

**Enforcement:** Only the body of `call_gemini()` is written; no other lines in `gemini_client.py` are touched. No dependencies are added to `pyproject.toml`.

**Test:** Visual diff review before commit.

### G3: Never invent token counts
If token counts are missing from the response (which should not happen in normal operation), the function should fail visibly rather than return made-up numbers like `0` or `-1`.

**Enforcement:** The code accesses `usage_metadata.prompt_token_count` directly without a fallback; if the attribute is missing, Python raises `AttributeError` and the call fails (which is correct behavior).

**Test:** This is enforced by Python itself — no explicit test needed. The test suite provides complete `usage_metadata` objects, so normal operation is covered.

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes (live test skipped unless `RUN_LIVE=1` is set).
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply, and the usage section shows positive integers for `input_tokens`, `output_tokens`, and `total_tokens`.
3. `uv run check.py` passes all 7 checks.
