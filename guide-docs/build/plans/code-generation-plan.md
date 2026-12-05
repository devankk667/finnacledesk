# Code Generation Plan — Module 1: `call_gemini()`

## File: `gemini_client.py`

### Step 1: Create the retry-decorated helper function
- [x] Write `_call_once(client, message_text, system_instruction)` that calls `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object (the one with `.text` and `.usage_metadata`)
- [x] Decorate this function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), retry=retry_if_exception_type(Exception))`

**Why this step:** Tenacity's retry decorator needs to wrap the actual API call. By putting it on a helper function, we keep the outer function's timing and error-handling logic clean. The decorator will catch any `Exception` raised by the Gemini call and retry up to 3 times total, waiting 1-4 seconds between attempts.

### Step 2: Implement the main function body
- [x] At the top of `call_gemini()`, record `start_time = time.time()`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Wrap the call in `try/except`:
  - **Try block:** Call `response = _call_once(client, message_text, system_instruction)`
  - Extract reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
  - Extract token counts from `response.usage_metadata`:
    - `input_tokens = response.usage_metadata.prompt_token_count`
    - `output_tokens = response.usage_metadata.candidates_token_count`
    - `total_tokens = response.usage_metadata.total_token_count`
  - Calculate duration: `duration = time.time() - start_time`
  - Return the dict: `{"reply": reply, "usage_metadata": {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}, "duration": duration}`
  - **Except block:** Catch tenacity's `RetryError` (which wraps the last exception after 3 attempts fail)
  - Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why this step:** The outer function measures total time (including retry waits), creates the client once (not on every retry), and converts tenacity's internal `RetryError` into the application-specific `GeminiAPIError` that `handler.py` expects.

### Step 3: Verify no other lines were changed
- [x] Confirm the imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator remain untouched
- [x] Confirm only the function body between the docstring and the end of the function was modified

**Why this step:** The given structure must be preserved so LangSmith tracing works correctly.

## Testing steps (after code is written)

### Step 4: Run the test suite
- [x] Run `uv run pytest tests/test_module1.py`
- [x] Verify all tests pass (the live test should be skipped automatically)
- [x] Quote the pytest summary line in the test report

**Why this step:** The locked tests verify correct API call structure, token counts, retry behavior, and error handling.

### Step 5: Test with the real Gemini API
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the JSON response has:
  - A non-empty `reply` field
  - A `usage` section with positive integers for `input_tokens`, `output_tokens`, `total_tokens`
- [x] Quote the usage section from the output

**Why this step:** This confirms the function works with the live API and returns real token counts.

### Step 6: Run all setup checks
- [x] Run `uv run check.py`
- [x] Verify all 7 checks pass
- [x] Quote each PASS line

**Why this step:** This validates the entire desk works end-to-end, including the chat endpoint that calls the handler.
