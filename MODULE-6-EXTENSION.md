# Module 6 Extension: Security Test Coverage for Link Tampering

**Date:** 2026-12-07  
**Motivation:** Systematic sabotage testing revealed a blind spot in the eval suite  
**Result:** 20 new security tests, 5 attack scenarios now detected

## What We Built

After completing Module 6, we conducted systematic "sabotage experiments" to find blind spots in the eval suite. We disabled five security protections one at a time and observed which eval cases caught each break.

**Key Finding:** Disabling signature verification (the HMAC check in `links.check_token()`) caused **zero eval failures**. All 14 cases stayed green despite a critical security protection being disabled.

This module extension adds comprehensive security tests that close that gap.

## Files Added

### 1. `EVAL-BLINDSPOTS.md`
Detailed research document with:
- Methodology for the five sabotage experiments
- Results table showing what was caught vs. missed
- Recommendations prioritized by risk

### 2. `tests/test_links_security.py`
20 security tests covering attack scenarios the evals don't reach:

**Tampering attacks (5 tests):**
- Forged signature
- Tampered decision (approve ↔ reject)
- Tampered claim ID
- Tampered expiry time
- Wrong signing key

**Expiry boundary conditions (2 tests):**
- Expired token rejected
- Token at exact expiry second rejected

**Malformed token detection (8 tests):**
- Missing parts
- Invalid claim ID format
- Invalid decision value
- Non-numeric expiry
- Short signature
- Non-hex signature
- Empty token
- None token

**Implementation verification (3 tests):**
- Constant-time comparison (code review)
- Different keys properly isolated
- Deterministic token generation

**Positive cases (2 tests):**
- Valid token accepted
- Reject decision works like approve

## Demonstration: GitHub Actions Comparison

### Branch: `main` (all protections working)
- Commit `c94c01b`: "Add security tests for link tampering blind spot"
- Result: ✅ **82 tests pass** (62 original + 20 security)
- GitHub Actions: **Green**

### Branch: `eval-blindspot-demo` (signature verification disabled)
- Commit `3f38a62`: "DEMO: Disable signature verification"  
  Commented out the `hmac.compare_digest` check in `links.check_token()`
- Commit `d38a9ac`: Cherry-picked the security tests
- Result: ❌ **5 security tests FAIL**, 15 pass
  - `test_forged_signature_rejected` - FAIL
  - `test_tampered_decision_rejected` - FAIL
  - `test_tampered_claim_id_rejected` - FAIL
  - `test_tampered_expiry_rejected` - FAIL
  - `test_different_key_rejects_token` - FAIL
- GitHub Actions: **Red**

**The demonstration proves:**
1. The original 14 eval cases can't detect disabled signature verification
2. The new security tests immediately catch all 5 tampering attack scenarios
3. CI now protects against link forgery, which was previously a blind spot

## Why the Evals Missed This

The `manager-decides` eval case tests the **happy path**:
- Insert a waiting claim
- Call `decide()` with valid approve link → "recorded"
- Call `decide()` with valid reject link → "already"

It tests "first click wins" (the atomic UPDATE), but never tests:
- Invalid signatures
- Tampered payloads
- Expired tokens

**This is a design limitation, not a bug.** The eval framework (`evals/scenarios.yaml` and `test_evals.py`) is for end-to-end scenarios from the user's perspective. Security boundary testing (what happens with malicious input) requires unit tests that directly call `links.check_token()` with crafted bad tokens.

## Impact

**Before:**
- 62 tests (14 evals + 48 unit tests)
- Link tampering attacks undetected
- Disabling signature verification: all tests stay green

**After:**
- 82 tests (14 evals + 48 unit tests + 20 security tests)
- 5 tampering scenarios explicitly tested
- Disabling signature verification: 5 tests fail immediately

**Coverage improvement:**
- `links.check_token()`: All branches now covered
- Attack scenarios: Forged, tampered, expired, malformed tokens all tested
- Timing attack protection: Verified by code review test

## Running the Tests

```bash
# Run all tests (should see 82 passed)
uv run pytest

# Run only the new security tests
uv run pytest tests/test_links_security.py -v

# Run with coverage to verify links.py is fully covered
uv run pytest tests/test_links_security.py --cov=links --cov-report=term-missing
```

## Interview Talking Points

**Question: "How do you know your security boundaries hold?"**

> "After Module 6, I ran sabotage experiments: disabled five protections one at a time and checked which evals caught each break. The eval suite missed disabled signature verification—all 14 cases stayed green even though forged approval links would be accepted. I added 20 security tests in `test_links_security.py` that explicitly test `links.check_token()` with forged signatures, tampered payloads, expired tokens, and malformed formats. Now when I disable the HMAC check, 5 tests immediately fail. The blind spot is closed: CI catches link tampering attacks that the original evals couldn't detect."

**Question: "What's the difference between evals and unit tests?"**

> "Evals test end-to-end scenarios from the user's perspective: submit a receipt, expect it approved or refused. They're in `evals/scenarios.yaml` and run on every GitHub push. Unit tests like `test_links_security.py` test individual functions with edge cases and attack scenarios. The eval `manager-decides` tests the happy path—valid tokens clicked twice. The security tests cover what an attacker would try: forged signatures, tampered decisions, expired tokens. Both are needed: evals prove the system works correctly, security tests prove it fails safely."

## Related Documentation

- `EVAL-BLINDSPOTS.md` - Full research report with all 5 sabotage experiments
- `tests/test_links_security.py` - The 20 security tests
- `checklists/module-6.md` - Original Module 6 requirements
- `links.py` - The Module 5 code being tested

## Lessons Learned

1. **Green tests don't mean complete coverage.** All evals passing felt good, but systematically breaking things revealed gaps.

2. **End-to-end tests miss boundary conditions.** Evals test realistic user flows; they don't test what happens when attackers send malicious input.

3. **Sabotage testing finds blind spots.** The five-break methodology (disable one protection, run tests, observe, revert) is more effective than guessing what might be missing.

4. **Security needs both kinds of tests.** Evals prove correct behavior; security unit tests prove safe failures.

5. **Document your reasoning.** `EVAL-BLINDSPOTS.md` shows *why* we added these tests, which helps the next person maintain them.

---

**Evidence commits:**
- Main branch: `c94c01b` - Security tests (all pass)
- Demo branch: `3f38a62`, `d38a9ac` - Broken verification caught by security tests
- GitHub Actions: Compare the two branches to see green vs. red

**Test count:** 82 total (62 original + 20 security)  
**Blind spot closed:** Link tampering now detected
