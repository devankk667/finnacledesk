# Requirement Verification Questions — Module 1

Fill in an `[Answer]: A` line under each question. I've marked my recommended option with ★.

---

## Q1 — Where should the retry logic live?

The function has two layers: an outer layer that measures total duration and catches everything, and an inner layer that calls Gemini. Tenacity's `@retry` decorator needs to wrap something. The options are:

**A.** Put `@retry` on a private inner function (`_call_once`) and call it from inside `call_gemini()`. The outer function measures time and converts the final tenacity error to `GeminiAPIError`. ★  
**B.** Put `@retry` directly on `call_gemini()` itself (between `@traceable` and `def`).  
**C.** Use a manual `for` loop with `try/except` to control retries by hand.  
**D.** Other (please describe).

**Why A:** Tenacity's decorator sits on a small helper, keeping the timing and error-conversion logic clean and separate. It also avoids stacking two decorators on the same function, which can confuse tracing tools.

[Answer]: A

---

## Q2 — What exception type should trigger a retry?

Tenacity needs to know which exceptions mean "try again" versus "give up immediately".

**A.** Retry on `Exception` (catch everything). ★  
**B.** Retry only on specific Google API exceptions (e.g. `google.api_core.exceptions.ServiceUnavailable`).  
**C.** Retry on `Exception` but exclude `KeyboardInterrupt` and `SystemExit`.  
**D.** Other (please describe).

**Why A:** The tests raise plain `RuntimeError("503 …")`, not a Google-specific type. Retrying on `Exception` matches what the tests expect and keeps the code simple. `KeyboardInterrupt` and `SystemExit` don't inherit from `Exception`, so they're already excluded.

[Answer]: A

---

## Q3 — What should `reply` be when `response.text` is empty or missing?

Gemini occasionally returns a response with no text (e.g. a safety filter blocked the output).

**A.** Return `""` (empty string). ★  
**B.** Return a fixed message like `"(no reply)"`.  
**C.** Raise `GeminiAPIError` and let the handler show its fallback message.  
**D.** Other (please describe).

**Why A:** The docstring says `""` if there is none. The handler in `handler.py` already handles empty replies gracefully, and the tests check for `"Hello from Gemini."` without special-casing empty strings.

[Answer]: A

---

## Q4 — Should `duration` include the time spent waiting between retries?

**A.** Yes — start the clock before the first attempt and stop it after the last one succeeds or fails. ★  
**B.** No — measure only the last successful (or final failing) call.  
**C.** Not important; any non-negative float is fine.  
**D.** Other (please describe).

**Why A:** A service desk operator reading costs in LangSmith wants to know how long the user waited in total, not just the last attempt.

[Answer]: A

---

## Assumptions I'm making (no answer needed — just tell me if any are wrong)

1. **`live` test is skipped automatically.** The `pytest.ini_options` in `pyproject.toml` doesn't have `RUN_LIVE=1`, so the `@pytest.mark.live` test will be collected but skipped by the marker, unless you explicitly set that variable. *(Actually: the marker is defined but not filtered — I'll verify this against the test file before writing code.)*
2. **`response.text` is the right attribute.** The `FakeClient` returns `SimpleNamespace(text="Hello from Gemini.", …)`, so accessing `.text` on the response is correct.
3. **No changes to `pyproject.toml`.** All required libraries (`tenacity`, `google-genai`, `langsmith`, `python-dotenv`) are already listed as dependencies.
4. **`MODEL_NAME = "gemini-3.5-flash-lite"` stays as given**, even though I haven't verified it against the live API. If the live test fails with a model-not-found error, that's a separate concern from this module.
