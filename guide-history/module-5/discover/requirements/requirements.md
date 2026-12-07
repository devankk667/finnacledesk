# Requirements — Module 5: Manager Approval Links

## Goal

Implement four functions in `links.py` that enable the manager to approve or reject claims via signed, tamper-proof links. The two core security guarantees are: (1) links cannot be forged or altered without invalidating them, and (2) only the first decision counts—a second click on the same link does nothing, even if both clicks arrive at the same moment.

## Functional Requirements

### FR1: Sign payloads with HMAC-SHA256
Implement `sign(payload: str, key: bytes) -> str` to compute the HMAC-SHA256 of a UTF-8 payload using the secret key, returned as 64 lowercase hexadecimal characters.

**Why:** The signature proves the desk created the link. An attacker without the key cannot forge a valid link.

**Test:** `sign("EXP-0035.approve.1800172800", b"k"*32)` returns the specific 64-character hash shown in the locked tests.

### FR2: Create signed tokens
Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` to create a token of the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts.

**Why:** Each link encodes the claim ID, decision (approve/reject), and expiry. The signature covers all three, so changing any breaks the link.

**Test:** Tokens must have exactly 4 dot-separated parts; changing any character in the first three breaks the signature.

### FR3: Verify tokens and check expiry
Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` to validate a token and return `(outcome, claim_id, decision)`.

**Validation rules:**
- **Form:** claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters (case-insensitive input, lowercase comparison).
- **Signature:** Recompute the signature using `sign()` and compare with `hmac.compare_digest()` (never `==`), to prevent timing attacks.
- **Expiry:** If `now >= expires_at`, the link has expired.

**Return values:**
- `("ok", claim_id, decision)` if the link is valid and not expired.
- `("expired", claim_id, decision)` if the signature is valid but `now >= expires_at`.
- `("invalid", "", "")` for any form error or signature mismatch.

**Why:** Timing attacks are real. If rejection time varies based on how many signature bytes matched, an attacker can forge a valid signature by trial-and-error. Use `hmac.compare_digest()` to take the same time regardless.

**Test:** Changing a single character (in claim_id, decision, expiry, or signature) breaks the token. Links become invalid exactly when `now >= expiry_time`.

### FR4: Record decisions atomically, "first click wins"
Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` to change a claim's status and decided_by only if the claim is still waiting.

**Atomicity:**
- Use one UPDATE with a WHERE clause: `WHERE claim_id = ? AND status = 'manager_review'`.
- Set status to `new_status` and decided_by to `'manager'`.
- Do not commit; `approvals.py` runs this inside its own transaction.

**Return value:**
- Return `True` if the UPDATE changed 1 row (this was the first click).
- Return `False` if the UPDATE changed 0 rows (claim not waiting, already decided).

**Why:** This is the atomic guarantee. Two simultaneous clicks cannot both pass a separate SELECT; only one can satisfy the WHERE clause. The rowcount reveals which click was first.

**Test:** First call returns True and changes status. Second call returns False and changes nothing, even if the second decision is different (approve then reject).

## Guardrails

**G1: Link integrity:** Every link must be cryptographically signed. Without the secret key, an attacker cannot create a valid link, change a decision, or swap claim IDs.

**G2: Timing safety:** Signature comparison must use `hmac.compare_digest()`. Never use `==` or other operators that return fast on mismatch.

**G3: First click atomicity:** Only one UPDATE, with WHERE status = 'manager_review'. This ensures no race condition; if two clicks arrive simultaneously, one satisfies the WHERE and the other does not.

**G4: Key secrecy:** The secret key must never be printed, logged, or committed to git. It lives in `data/approval.key` (which is in .gitignore), created by `approvals.py` on first use.

**G5: No transaction management:** `record_decision()` does not commit or rollback. `approvals.py` manages the transaction boundary.

## How Each Requirement Will Be Tested

- **FR1:** Call `sign()` with the test key and payload, assert the returned 64-character hex matches the expected hash.
- **FR2:** Call `make_token()`, assert the form is exactly 4 dot-separated parts; verify that changing any part breaks the signature.
- **FR3:** Call `check_token()` on valid tokens (returns "ok"), expired tokens (returns "expired"), forged signatures (returns "invalid"), malformed tokens (returns "invalid"). Test case-insensitive hex in the input.
- **FR4:** Create an in-memory SQLite database with a claims table; call `record_decision()` twice on the same claim with different statuses. First call returns True and changes status; second returns False and status unchanged.

## Learning Points

This module teaches two foundational security practices for keeping a person in charge:

1. **Cryptographic signatures prevent forgery.** An attacker cannot change the decision or claim ID in a link without the secret key. This prevents an email interceptor or DNS hijack from silently swapping "Approve" for "Reject".

2. **Atomic operations prevent race conditions.** The WHERE clause in UPDATE ensures only one concurrent click can win. This prevents double-submissions, accidental changes, and browser retransmissions from changing the manager's mind.

Together, these ensure the manager's decision is *final, authoritative, and verifiable* — which is what it means for a person to stay in charge of an AI system's decisions.
