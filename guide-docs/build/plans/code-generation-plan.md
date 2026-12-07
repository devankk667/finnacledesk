# Code Generation Plan — Module 5: Manager Approval Links

## Step 1: Read the existing links.py file
- [x] Read the current `links.py` to see the function signatures and docstrings (the contract).

## Step 2: Implement sign(payload: str, key: bytes) -> str
- [x] Import `hmac` and `hashlib` at the top of the file.
- [x] Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256)` to compute the HMAC.
- [x] Call `.hexdigest()` to get the hex representation.
- [x] The result is automatically lowercase hex.

## Step 3: Implement make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`.
- [x] Call `sign(payload, key)` to get the signature.
- [x] Return `f"{payload}.{signature}"`.

## Step 4: Implement check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]
- [x] Parse the token by splitting on `.` into 4 parts: claim_id, decision, expiry_text, supplied_signature.
- [x] Validate the form:
  - [x] claim_id matches regex `EXP-\d+`
  - [x] decision is in {"approve", "reject"}
  - [x] expiry_text matches regex `\d+` (all digits)
  - [x] supplied_signature matches regex `[0-9a-fA-F]{64}` (64 hex characters, case-insensitive)
- [x] If any validation fails, return `("invalid", "", "")`.
- [x] Reconstruct the payload (first 3 parts): `".".join(parts[:3])`.
- [x] Compute the expected signature: `sign(payload, key)`.
- [x] Compare with supplied signature using `hmac.compare_digest(sign(...), supplied_signature.lower())`.
- [x] If signatures don't match, return `("invalid", "", "")`.
- [x] Parse expiry: `expiry_int = int(expiry_text)`.
- [x] Check expiry: if `now >= expiry_int`, return `("expired", claim_id, decision)`.
- [x] If all checks pass, return `("ok", claim_id, decision)`.

## Step 5: Implement record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool
- [x] Execute one UPDATE statement with a WHERE clause:
  ```sql
  UPDATE claims SET status = ?, decided_by = 'manager' 
  WHERE claim_id = ? AND status = 'manager_review'
  ```
  with parameters `(new_status, claim_id)`.
- [x] Check the rowcount: if `cursor.rowcount == 1`, this was the first click (return True).
- [x] Otherwise, the claim was not waiting (return False).
- [x] Do NOT commit; `approvals.py` manages transactions.

## Step 6: Run the locked tests
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all 9 tests pass.
- [x] Quote the summary line showing "9 passed".

## Step 7: Run all tests
- [x] Run `uv run pytest` and verify all tests pass (including earlier modules' tests).
- [x] Quote the summary line showing all passed.

## Step 8: Run check.py
- [x] Run `uv run check.py` and verify all checks pass.
- [x] Quote the final line "✓ All checks passed!".

## Step 9: Test the approval flow with approvals.py
- [x] Run `uv run approvals.py list` and verify there is at least one claim waiting for the manager.
- [x] If no claims are waiting, file one first:
  ```
  uv run ask.py --receipt receipts/RC-10.png --as E013
  uv run ask.py "Yes, file it" --as E013
  ```
- [x] Then run `uv run approvals.py list` again to see the Approve and Reject links.
- [x] Copy the Approve link.
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify the output is "Decision recorded: approved".
- [x] Run the same command again and verify the output is "Decision already recorded: approved. Nothing was changed."
- [x] Quote both outputs.

## Step 10: Write a short test report
- [x] Quote the summary line from `uv run pytest tests/test_module5.py` (9 passed).
- [x] Quote the summary line from `uv run pytest` (all tests passed).
- [x] Quote the final line from `uv run check.py` (all checks passed).
- [x] Quote the approval flow outputs showing "Decision recorded" then "Decision already recorded".
