# Requirements — Module 2: RAG over the handbook

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook instead of from Gemini's training data. The desk must show verifiable sources: only rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Split the handbook into searchable passages
The function `split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns one passage per rule. The FinWorks Finance handbook has 12 rules, each starting with a heading that matches the pattern `### FIN-XXX Title` (where XXX is a 3-digit number). Each passage is a dict with:
- `rule_id`: the ID extracted from the heading (e.g., "FIN-001")
- `title`: the title extracted from the heading (e.g., "Meals")
- `text`: the rule's content, running from the line after its heading to the line before the next heading (or end of file), with whitespace stripped
- `full_content`: the text that will be embedded, formatted as `"{rule_id} {title}\n\n{text}"`

A rule's text must not include the next rule's heading or content.

**Test:** `test_the_handbook_splits_into_its_12_rules` checks there are exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has title "Meals", contains "2,500" (from its own text), does not contain "FIN-003" (the next rule), and `full_content` starts with "FIN-001 Meals".

### FR2: Find the closest passages by semantic similarity
The function `search(question)` in `handbook_search.py` takes a user's question and returns the TOP_K (5) handbook passages that are semantically closest to it. It:
1. Converts the question to a vector using `embed_question(question)`
2. Opens the Chroma collection using `open_collection()`
3. Queries the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. Returns a list of passage dicts, best match first, each containing `rule_id`, `title`, `text`, `source` (from Chroma metadata) and `score` (computed)

The score measures how close the passage is to the question, from 0 (unrelated) to 1 (identical meaning). It's calculated as `1 - cosine_distance`, where cosine_distance comes from Chroma. If the distance is outside [0, 2] due to numerical precision, the score is clamped to [0, 1].

If the collection has fewer than TOP_K passages, return whatever is available (not an error).

**Test:** `test_the_closest_rule_comes_first` checks that for question "How many days do I have to claim?", FIN-003 (the claims deadline rule) comes first with a score > 0.99. `test_passages_are_best_first_with_all_their_fields` verifies scores are sorted descending, all in [0, 1], and each passage has the required fields.

### FR3: Show only rule IDs the search actually found
The function `found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply and filters them against the passages the search returned. It returns a list of rule IDs (strings) that:
- Appear in the reply (matched by the regex pattern `RULE_ID` defined in handbook_search.py: `r"\b[A-Z]+-\d{3}\b"`)
- AND also appear in the `passages` list (checked by comparing against each passage's `rule_id` field)
- In the order the reply first mentions them (deduplicated: each ID appears only once)

A rule ID that Gemini invents (like FIN-099 when no such rule exists) is never included in the result, even if the reply mentions it. This prevents showing fake sources to users.

The function is plain Python with no AI call. Matching is case-sensitive: only uppercase IDs like "FIN-001" count (the regex already enforces this).

**Test:** `test_only_rule_ids_the_search_found_are_kept` checks that given passages with FIN-001 and FIN-003, and a reply mentioning "FIN-099 and FIN-001... (FIN-001)", the result is `["FIN-001"]` (FIN-099 filtered out, FIN-001 deduplicated). `test_a_made_up_rule_is_never_shown_as_a_source` integrates with the handler to confirm that when Gemini's reply mentions FIN-099, the citations list excludes it.

## Guardrails

### G1: Rule text boundaries are correct
When splitting the handbook, each rule's text must end before the next rule's heading starts. If a rule accidentally includes the next rule's heading or text, search results will be wrong (one passage covering multiple rules).

**Enforcement:** The splitting logic finds all headings first, then slices text between consecutive headings. The test verifies FIN-001's text does not contain "FIN-003".

**Test:** `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text excludes the next rule.

### G2: Scores are always in [0, 1]
The UI and handler expect scores from 0 to 1. A score outside this range (e.g., negative due to floating-point error) would confuse confidence calculations.

**Enforcement:** After computing `1 - distance`, clamp the result: `max(0.0, min(1.0, score))`.

**Test:** `test_passages_are_best_first_with_all_their_fields` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### G3: Never show unverified sources
If `found_rule_ids()` returns an ID that wasn't in the search results, the desk would cite a rule as a source when it never gave that rule to Gemini. This breaks trust: users can't verify the answer.

**Enforcement:** `found_rule_ids()` filters the extracted IDs against `passages` before returning them. Only IDs with `any(p["rule_id"] == id for p in passages)` are included.

**Test:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` both verify filtering.

### G4: Preserve existing structure
The download, cleaning, embedding, and Chroma setup in `build_index.py` are given and must not change. The handler's integration with search and the UI are given. Only the three functions are modified.

**Enforcement:** Code review before commit.

**Test:** Visual diff review.

## Success Criteria
1. `uv run pytest tests/test_module2.py` passes all tests (live test skipped unless `RUN_LIVE=1`).
2. `uv run build_index.py` ends with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and the citations list contains only rules the reply actually names.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 (because it doesn't exist in the handbook).
5. `uv run check.py` passes all checks.

## How RAG Works (Explanation)

Retrieval-Augmented Generation (RAG) combines search with AI generation:

1. **Index building (offline):** The handbook is split into passages, each embedded as a vector (a list of numbers capturing its meaning), and stored in a vector database (Chroma).

2. **Search (at query time):** The user's question is embedded with the same model. Chroma finds the passages whose vectors are closest (smallest cosine distance = most similar meaning).

3. **Generation (at query time):** The top passages are given to Gemini as context. Gemini generates an answer based on them, citing rule IDs.

4. **Source verification (at query time):** `found_rule_ids()` checks which rule IDs Gemini mentioned actually came from the search, filtering out hallucinations.

**Why this matters:** Without RAG, Gemini answers from its training data (which may be outdated or wrong for company-specific rules). With RAG, answers come from the current handbook, and every answer is backed by verifiable sources.
