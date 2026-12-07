# Requirements Verification Questions — Module 5: Manager Approval Links

Please answer each question. Mark your choice (A, B, C, D, or Other) and fill in the `[Answer]:` line.

---

## Q1: What is the signature for in the token?

A link's token is `claim_id.decision.expiry.signature`. What security property does the signature protect?

**A.** It prevents the manager from changing the decision (approve ↔ reject) in the URL  
**B.** It prevents the manager from changing the claim_id or expiry in the URL  
**C.** It proves the link came from the desk, not from a forged email or Slack message  
**D.** All of the above — the signature covers claim_id, decision, and expiry, so changing any of them breaks it  

**Recommended:** D — The signature (HMAC-SHA256) covers all three parts. The manager can't alter the link without invalidating it, and an attacker can't forge a link without the secret key. This is what keeps a person in charge: only the desk can create valid links.

[Answer]: D

---

## Q2: Why use hmac.compare_digest() instead of ==?

When checking if the signature matches, the code should use `hmac.compare_digest(computed_sig, supplied_sig)` instead of `computed_sig == supplied_sig`. Why?

**A.** It's faster  
**B.** It prevents timing attacks: a forged signature that's partially correct doesn't take longer to reject  
**C.** It prevents the attacker from using the rejection time to guess the right characters  
**D.** Both B and C (they're the same thing)  

**Recommended:** D — Timing attacks are real. If the rejection time varies based on how many signature bytes matched, an attacker can forge a valid signature by trial-and-error, learning one character at a time. Using compare_digest() takes the same time regardless of where the signature differs.

[Answer]: D

---

## Q3: What does "first click wins" mean, and why is it important?

If the manager clicks Approve on a link, and then immediately clicks Reject on the same link (or the browser retransmits the first request), what should happen?

**A.** The second click should Reject the claim, overwriting the Approve  
**B.** The second click should fail with an error message  
**C.** The first decision (Approve) should stand; the second click should do nothing  
**D.** Both clicks should trigger warnings, and a human must resolve the conflict  

**Recommended:** C — Only the first decision counts. This prevents accidental changes and double-submissions. It's enforced in code with an atomic UPDATE that includes `WHERE status = 'manager_review'`. After the first click, status changes to 'approved' or 'rejected', so the second click's UPDATE matches zero rows.

[Answer]: C

---

## Q4: How should record_decision() detect "this was the first click"?

The function receives a database connection and needs to atomically:
1. Check that the claim is still waiting (status = 'manager_review')
2. Change the status and decided_by
3. Tell the caller whether this was the first click

What's the right approach?

**A.** Read the status first; if it's 'manager_review', then write; return True if the write succeeded  
**B.** Do a single UPDATE with WHERE status = 'manager_review'; return True if rowcount == 1  
**C.** Use SELECT FOR UPDATE to lock the row, then read and write  
**D.** Neither; use a flag column in the database that increments  

**Recommended:** B — This is atomic and race-condition-safe. Two simultaneous clicks could both pass a separate SELECT; but only one can satisfy the WHERE clause in UPDATE. The rowcount tells us: 1 means first click, 0 means already decided.

[Answer]: B

---

## Q5: Why should the secret key never be logged or printed?

**A.** It wastes disk space  
**B.** If the key is logged in a debug file or git history, an attacker with access to old backups can forge valid links  
**C.** It's unprofessional  
**D.** Both A and B  

**Recommended:** B — The key is the crown jewel. If it's ever exposed (even in git history, which is never truly deleted), an attacker can sign forged links and bypass all approval checks. Keep it in a file, never in code, never printed.

[Answer]: B

---

## Assumptions

Based on the task and rules, I am assuming:

1. **The signature is computed over only the first three parts** of the token (claim_id.decision.expiry), not including the signature itself. This is stated in the docstring.

2. **The expiry is always a Unix timestamp** (seconds since 1970 UTC), never a formatted date string. This matches the test cases.

3. **Each token is used only once**, but it doesn't expire from the database. The same link can be shared multiple times; the first click decides, later clicks do nothing.

4. **The secret key is 32 bytes** (256 bits), as shown by the test using `b"k" * 32` and the production key creation using `secrets.token_bytes(32)`.

5. **The decided_by column is always set to 'manager'** when a manager clicks, never 'AUTO-001' or any other value. This distinguishes manager decisions from automatic approvals.

6. **The claim's status table has these values**: 'manager_review' (waiting), 'approved', 'rejected', 'refused'. Only 'manager_review' rows can be changed by record_decision().

7. **No transaction management is needed in record_decision()**; approvals.py wraps the call in its own transaction (BEGIN IMMEDIATE, COMMIT, ROLLBACK).

Do any of these assumptions need clarification or correction?
