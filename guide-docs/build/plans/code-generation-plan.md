# Code Generation Plan — Module 2: RAG over the handbook

This plan lists every step to implement the three functions. Each checkbox will be ticked as the step completes.

## Step 1: Implement `split_into_rules()` in `build_index.py`

- [x] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule headings with their positions
- [x] Convert matches to a list and extract (rule_id, title, start_position) for each
- [x] For each rule, calculate where its text starts (after the heading line) and ends (at next heading or end of text)
- [x] Slice the text for each rule and strip whitespace
- [x] Build the dict with `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Return the list of rule dicts

**Why these steps:** Regex finds the headings, then we slice text between consecutive headings. The full_content format matches what embed_passages() expects and what the tests verify.

## Step 2: Implement `search()` in `handbook_search.py`

- [x] Call `embed_question(question)` to get the question's vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query Chroma with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract the results from Chroma's response: `ids[0]`, `metadatas[0]`, `distances[0]`
- [x] Loop through results and build passage dicts with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))` for each passage
- [x] Return the list of passages (Chroma already sorted them best-first)

**Why these steps:** Chroma's query returns lists of lists (batch format). We take index [0] because we query one question. The score clamping ensures it stays in [0, 1] despite floating-point precision issues.

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`

- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter and deduplicate: iterate through extracted IDs, add each to result list only if it's in the valid set and not already in the result
- [x] Return the filtered list

**Why these steps:** The regex extracts all IDs Gemini mentioned. The set gives O(1) lookup for filtering. Iterating preserves the order Gemini first mentioned each ID, and checking "not in result" deduplicates.

## Step 4: Run all tests

- [x] Run `uv run pytest tests/test_module2.py` and verify all 6 non-live tests pass
- [x] Check the output includes the pytest summary line showing "6 passed, 1 skipped"

**Why this step:** The tests verify the functions work correctly before we build the real index or use the real API.

## Step 5: Build the handbook index

- [x] Run `uv run build_index.py` and verify it completes successfully
- [x] Check the final output line says "Rules indexed: 12"

**Why this step:** This creates the real Chroma index from the handbook, using our `split_into_rules()` implementation with Gemini embeddings.

## Step 6: Test with real queries via ask.py

- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 appears in citations
- [x] Check that the citations list only contains rule IDs that the reply actually mentions
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099 appears (since it doesn't exist)

**Why these steps:** These integration tests verify the full RAG flow works: search finds rules, Gemini uses them, and `found_rule_ids()` filters out made-up IDs like FIN-099.

## Step 7: Run check.py for code quality

- [x] Run `uv run check.py` and verify all checks pass

**Why this step:** Ensures code quality standards are met (formatting, linting, etc.).
