# Requirement Verification Questions — Module 2

Fill in an `[Answer]: A` line under each question. I've marked my recommended option with ★.

---

## Q1 — How should `split_into_rules()` extract rule boundaries?

The handbook has headings like `### **FIN-001 Meals**`. The pattern `RULE_ID_PATTERN` already captures the ID and title. The question is: where does each rule's text end?

**A.** A rule's text runs from the line after its heading until the line before the next `### ` heading (or end of file), with leading/trailing whitespace stripped. ★  
**B.** A rule's text runs from the line after its heading until the next blank line.  
**C.** A rule's text includes the heading itself plus everything until the next heading.  
**D.** Other (please describe).

**Why A:** The task says "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one." This means we need to find all headings, then slice the text between them. The test confirms "FIN-003 must not appear in FIN-001's text."

[Answer]: A

---

## Q2 — What should `search()` return when Chroma's distance is negative or > 1?

Cosine distance is usually 0 to 2, but edge cases (numerical precision) can produce values slightly outside this range.

**A.** Clamp the score: `max(0.0, min(1.0, 1 - distance))` to keep it in [0, 1]. ★  
**B.** Return the raw `1 - distance` even if it's outside [0, 1].  
**C.** Raise an error if distance is outside [0, 2].  
**D.** Other (please describe).

**Why A:** The requirement says "score from 0 to 1, kept between 0 and 1." Clamping handles any numerical edge cases gracefully. The test checks `0.0 <= s <= 1.0 for all scores`.

[Answer]: A

---

## Q3 — How should `found_rule_ids()` handle duplicate mentions?

If the reply says "See FIN-001 for meals. FIN-001 also covers...", should FIN-001 appear once or twice in the result?

**A.** Return each rule ID only once, in the order the reply first mentions it. ★  
**B.** Return each rule ID every time it appears.  
**C.** Return rule IDs in alphabetical order, deduplicated.  
**D.** Other (please describe).

**Why A:** The requirement says "in the order the reply first names them." The handler uses this list to build citations, and showing the same citation twice would be confusing. The test example `"Per FIN-099 and FIN-001, meals are covered (FIN-001)."` expects `["FIN-001"]` once, not twice.

[Answer]: A

---

## Q4 — Should `found_rule_ids()` be case-sensitive when matching rule IDs?

The pattern is `r"\b[A-Z]+-\d{3}\b"` (uppercase), but what if the reply says "fin-001" (lowercase)?

**A.** Match case-insensitively: convert both the reply and the passage IDs to uppercase before comparing. ★  
**B.** Match case-sensitively: only uppercase IDs count.  
**C.** Not important; Gemini always returns uppercase IDs.  
**D.** Other (please describe).

**Why A:** Gemini is usually consistent, but being defensive costs nothing. Using case-insensitive matching ensures we don't miss a valid citation if Gemini formats it differently. However, the RULE_ID pattern already specifies uppercase, so B is also reasonable if we trust the pattern to only match correctly-formatted IDs.

**Actually, reconsider:** The pattern `RULE_ID` in handbook_search.py is `r"\b[A-Z]+-\d{3}\b"`, which only matches uppercase. If Gemini returns "fin-001", the pattern won't match it anyway. So case-insensitive comparison isn't needed — the regex already enforces uppercase. **Recommendation changes to B.**

[Answer]: B

---

## Q5 — How should `search()` handle the case where the collection is empty or has fewer than TOP_K items?

**A.** Return whatever Chroma returns, which may be fewer than TOP_K items. ★  
**B.** Raise an error if fewer than TOP_K results are available.  
**C.** Pad the results with empty dicts to always return exactly TOP_K items.  
**D.** Other (please describe).

**Why A:** The test checks `len(passages) <= handbook_search.TOP_K`, which allows fewer results. Chroma's `query(n_results=TOP_K)` naturally returns fewer if the collection is smaller.

[Answer]: A

---

## Assumptions I'm making (no answer needed — just tell me if any are wrong)

1. **The handbook heading format is consistent.** All rule headings match `### **FIN-XXX Title**` with the bold markers. The `clean_markdown()` function in build_index.py removes these markers, so by the time `split_into_rules()` sees the text, headings are `### FIN-001 Meals` (no bold markers).

2. **Chroma's query returns results sorted by distance.** The `collection.query()` method returns results best-match-first (lowest distance first), so we don't need to sort them ourselves.

3. **The `full_content` field should be exactly `{rule_id} {title}\n\n{text}`.** The docstring says this, and the test checks that `full_content.startswith("FIN-001 Meals")`.

4. **Chroma returns distances as a list of lists.** The result structure is `{"distances": [[d1, d2, ...]], "ids": [[id1, id2, ...]], "metadatas": [[m1, m2, ...]]}` where the outer list is for multiple queries (we only have one).

5. **The passage dict from `search()` should include the metadata fields plus the score.** Looking at handler.py, it accesses `p["rule_id"]`, `p["title"]`, `p["text"]`, `p["source"]`, and `p["score"]`. All except `score` come from Chroma's metadata.

6. **The rule_id in metadata is redundant but required.** Looking at build_index.py, the metadata includes `"rule_id": rule["rule_id"]`, and the ID is also used as the Chroma document ID. Both are probably needed: the ID for Chroma lookups, the metadata for search results.
