# Test Report — Module 2: RAG over the handbook

## Test Execution Summary

All tests passed successfully. Module 2 is complete and functional.

## 1. Unit Tests — `uv run pytest tests/test_module2.py`

```
======================== 6 passed, 1 skipped in 0.97s =========================
```

**Result:** ✓ PASS — All 6 non-live tests passed, 1 live test skipped (as expected).

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` — Verified 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` — Verified FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` — Verified search returns best match first with high score
- `test_passages_are_best_first_with_all_their_fields` — Verified all passage fields and score range
- `test_only_rule_ids_the_search_found_are_kept` — Verified filtering in `found_rule_ids()`
- `test_a_made_up_rule_is_never_shown_as_a_source` — Integration test with handler

## 2. Index Building — `uv run build_index.py`

```
  - Rules indexed: 12
```

**Result:** ✓ PASS — Index built successfully with exactly 12 rules.

The script:
1. Downloaded the handbook (3,916 characters)
2. Split it into 12 rules using `split_into_rules()`
3. Generated embeddings for all 12 passages using Gemini
4. Stored them in ChromaDB with cosine distance metric

## 3. Integration Test — Meal Limit Query

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply:** "Your meal limit depends on your grade (as set out in HR-017), which applies to the whole bill for a meal during business travel or a working day spent on client work (FIN-001)..."

**Citations:** `["FIN-001"]`

**Result:** ✓ PASS — FIN-001 cited correctly. The reply also mentions HR-017, but only FIN-001 appears in citations because only FIN-001 was in the search results (the passages returned by the handbook search).

## 4. Integration Test — Non-existent Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply:** "The handbook doesn't cover the question. Please ask the Finance team."

**Citations:** None (no "citations" field in response)

**Result:** ✓ PASS — No citation for FIN-099 (which doesn't exist). The desk correctly states the handbook doesn't cover it.

## 5. Code Quality Checks — `uv run check.py`

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ PASS — All checks passed:
- .env settings have values
- GET / returns the chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing is configured
- handle() returns a reply
- Handbook index exists

## Implementation Details

### `split_into_rules()` in build_index.py
- Uses `re.finditer(RULE_ID_PATTERN, text)` to find all headings
- Slices text between consecutive headings
- Returns 12 rule dicts with rule_id, title, text, and full_content

### `search()` in handbook_search.py
- Embeds the question using `embed_question()`
- Opens the collection using `open_collection()`
- Queries Chroma for TOP_K (5) closest passages
- Calculates scores as `1 - cosine_distance`, clamped to [0, 1]
- Returns passages sorted best-first (by Chroma)

### `found_rule_ids()` in handbook_search.py
- Extracts rule IDs from reply using `RULE_ID.findall()`
- Filters against valid IDs from search results
- Deduplicates while preserving order
- Returns only IDs that the search actually found

## Conclusion

All success criteria met:
1. ✓ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 only
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✓ `uv run check.py` passes every line (8/8)

Module 2 is complete and ready for deployment.
