# Execution Plan — Module 2: RAG over the handbook

## Files to change

### 1. `build_index.py` — `split_into_rules(text)`
**What changes:** Fill in the body of `split_into_rules(text)` to parse the cleaned handbook markdown.

**Why:** The handbook text needs to be split into individual rules before they can be embedded and indexed. Each rule becomes one searchable passage.

**Approach:**
- Use `RULE_ID_PATTERN` (already defined: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`) with `re.finditer()` to find all rule headings
- For each match, extract the rule_id (group 1) and title (group 2)
- Slice the text from after one heading to before the next heading (or end of file) to get each rule's content
- Build dicts with `rule_id`, `title`, `text` (stripped), and `full_content` = `f"{rule_id} {title}\n\n{text}"`
- Return the list of dicts in handbook order

**Lines of code:** Approximately 20-25 lines.

### 2. `handbook_search.py` — `search(question)`
**What changes:** Fill in the body of `search(question)` to find the closest handbook passages.

**Why:** This is the retrieval step of RAG. It finds which rules are most relevant to the user's question.

**Approach:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from Chroma's response structure: `ids[0]`, `metadatas[0]`, `distances[0]`
- For each result, build a passage dict with metadata fields plus `score = max(0.0, min(1.0, 1 - distance))`
- Return the list (already sorted best-first by Chroma)

**Lines of code:** Approximately 15-20 lines.

### 3. `handbook_search.py` — `found_rule_ids(reply, passages)`
**What changes:** Fill in the body of `found_rule_ids(reply, passages)` to filter rule IDs.

**Why:** This prevents showing made-up sources. Gemini might cite rules that don't exist or weren't in the search results.

**Approach:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in Gemini's reply
- Build a set of rule IDs from `passages`: `{p["rule_id"] for p in passages}`
- Filter the extracted IDs, keeping only those in the passages set
- Deduplicate while preserving order: iterate through extracted IDs, adding each to the result list only if not already present and if it's in the passages set
- Return the filtered list

**Lines of code:** Approximately 8-12 lines.

## Tests to run

The existing `tests/test_module2.py` has 6 tests that cover all three functions:
- `test_the_handbook_splits_into_its_12_rules` — verifies 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` — verifies FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` — verifies search returns best match first with high score
- `test_passages_are_best_first_with_all_their_fields` — verifies all passage fields and score range
- `test_only_rule_ids_the_search_found_are_kept` — verifies filtering in `found_rule_ids()`
- `test_a_made_up_rule_is_never_shown_as_a_source` — integration test with handler

Plus one live test (skipped unless `RUN_LIVE=1`):
- `test_live_the_meal_question_finds_fin_001` — verifies real index works

These tests are locked and must not be changed.

## What I will NOT do

1. **Not changing given parts of `build_index.py`:** The download, `clean_markdown()`, `embed_passages()`, and `build_index()` functions stay exactly as they are.

2. **Not changing given parts of `handbook_search.py`:** The `open_collection()` and `embed_question()` functions stay as they are. I'll use them, not reimplement them.

3. **Not changing `handler.py`:** The integration with search and the confidence scoring are given.

4. **Not changing `main.py`, `ui/`, `ask.py`, or `check.py`:** These already work and integrate with the search functions.

5. **Not changing `tests/test_module2.py`:** The tests are locked. If I want additional tests, I'll create a new file.

6. **Not catching errors from `open_collection()`:** If the index hasn't been built, `open_collection()` raises a clear `FileNotFoundError` with message "The handbook index is missing. Please run: uv run build_index.py". The `search()` function should not catch this error — letting it propagate gives the user a clear action to take.

7. **Not using AI in `found_rule_ids()`:** This function is plain Python with regex and set operations. No calls to Gemini or any other AI.

8. **Not estimating or inventing scores:** Scores come directly from `1 - distance` where distance is from Chroma. Never made up.

## Order of work

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run `uv run pytest tests/test_module2.py` to verify all tests pass
5. Run `uv run build_index.py` to build the index (should end with "Rules indexed: 12")
6. Run `uv run ask.py "What is my meal limit?" --as E012` to test with real Gemini
7. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify fake IDs are filtered
8. Run `uv run check.py` to verify all checks pass
