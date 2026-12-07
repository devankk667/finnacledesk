"""Security tests for Module 5 signed approval links.

These tests cover boundary conditions that the eval suite doesn't reach:
- Forged signatures
- Tampered payloads
- Expired tokens
- Malformed formats

The evals test the happy path (valid token clicked twice). These tests ensure
the security boundaries hold under attack.
"""

import time

import links


KEY = b"test-key-32-bytes-for-hmac!!"  # 32 bytes for HMAC-SHA256


def test_valid_token_accepted():
    """A properly signed, non-expired token returns 'ok'."""
    now = int(time.time())
    expires_at = now + 3600  # 1 hour from now
    token = links.make_token("EXP-0035", "approve", expires_at, KEY)
    
    outcome, claim_id, decision = links.check_token(token, KEY, now)
    
    assert outcome == "ok"
    assert claim_id == "EXP-0035"
    assert decision == "approve"


def test_forged_signature_rejected():
    """A token with an invalid signature returns 'invalid'."""
    now = int(time.time())
    expires_at = now + 3600
    # Build a token with the right format but wrong signature
    fake_token = f"EXP-0035.approve.{expires_at}.{'0' * 64}"
    
    outcome, claim_id, decision = links.check_token(fake_token, KEY, now)
    
    assert outcome == "invalid"
    assert claim_id == ""
    assert decision == ""


def test_tampered_decision_rejected():
    """Changing 'approve' to 'reject' in a valid token is detected."""
    now = int(time.time())
    expires_at = now + 3600
    # Make a valid approve token
    valid_token = links.make_token("EXP-0035", "approve", expires_at, KEY)
    # Tamper with it: change approve to reject
    tampered_token = valid_token.replace(".approve.", ".reject.")
    
    outcome, claim_id, decision = links.check_token(tampered_token, KEY, now)
    
    assert outcome == "invalid", "Tampering with the decision should invalidate the signature"
    assert claim_id == ""
    assert decision == ""


def test_tampered_claim_id_rejected():
    """Changing the claim ID in a valid token is detected."""
    now = int(time.time())
    expires_at = now + 3600
    valid_token = links.make_token("EXP-0035", "approve", expires_at, KEY)
    # Tamper: try to use this token for a different claim
    tampered_token = valid_token.replace("EXP-0035", "EXP-0999")
    
    outcome, claim_id, decision = links.check_token(tampered_token, KEY, now)
    
    assert outcome == "invalid", "Changing the claim ID should invalidate the signature"
    assert claim_id == ""
    assert decision == ""


def test_tampered_expiry_rejected():
    """Extending the expiry time in a valid token is detected."""
    now = int(time.time())
    expires_at = now + 3600
    valid_token = links.make_token("EXP-0035", "approve", expires_at, KEY)
    # Tamper: try to extend the expiry by changing the timestamp
    new_expiry = expires_at + 86400  # Add 24 hours
    tampered_token = valid_token.replace(str(expires_at), str(new_expiry))
    
    outcome, claim_id, decision = links.check_token(tampered_token, KEY, now)
    
    assert outcome == "invalid", "Extending expiry should invalidate the signature"
    assert claim_id == ""
    assert decision == ""


def test_expired_token_rejected():
    """A valid signature but expired timestamp returns 'expired'."""
    now = int(time.time())
    expires_at = now - 3600  # Expired 1 hour ago
    token = links.make_token("EXP-0035", "approve", expires_at, KEY)
    
    outcome, claim_id, decision = links.check_token(token, KEY, now)
    
    assert outcome == "expired"
    assert claim_id == "EXP-0035"
    assert decision == "approve"


def test_token_at_exact_expiry_rejected():
    """A token checked at exactly its expiry second is expired (boundary condition)."""
    now = int(time.time())
    expires_at = now
    token = links.make_token("EXP-0035", "approve", expires_at, KEY)
    
    outcome, claim_id, decision = links.check_token(token, KEY, now)
    
    assert outcome == "expired", "Token should be expired at expiry time (not 'ok')"


def test_malformed_token_no_dots_rejected():
    """A token with missing parts returns 'invalid'."""
    outcome, claim_id, decision = links.check_token("EXP-0035-approve", KEY, int(time.time()))
    
    assert outcome == "invalid"
    assert claim_id == ""
    assert decision == ""


def test_malformed_token_wrong_claim_format_rejected():
    """A token with invalid claim ID format returns 'invalid'."""
    now = int(time.time())
    expires_at = now + 3600
    # Claim IDs must match EXP-\d+
    bad_token = links.make_token("CLAIM-123", "approve", expires_at, KEY)
    
    outcome, claim_id, decision = links.check_token(bad_token, KEY, now)
    
    assert outcome == "invalid", "Claim ID must match EXP-\\d+ pattern"


def test_malformed_token_invalid_decision_rejected():
    """A token with a decision other than 'approve' or 'reject' returns 'invalid'."""
    now = int(time.time())
    expires_at = now + 3600
    # Decisions must be exactly 'approve' or 'reject'
    bad_token = links.make_token("EXP-0035", "accept", expires_at, KEY)
    
    outcome, claim_id, decision = links.check_token(bad_token, KEY, now)
    
    assert outcome == "invalid", "Decision must be 'approve' or 'reject'"


def test_malformed_token_non_numeric_expiry_rejected():
    """A token with non-numeric expiry returns 'invalid'."""
    fake_token = "EXP-0035.approve.tomorrow." + "0" * 64
    
    outcome, claim_id, decision = links.check_token(fake_token, KEY, int(time.time()))
    
    assert outcome == "invalid"


def test_malformed_token_short_signature_rejected():
    """A token with signature shorter than 64 hex chars returns 'invalid'."""
    now = int(time.time())
    expires_at = now + 3600
    fake_token = f"EXP-0035.approve.{expires_at}.abc123"
    
    outcome, claim_id, decision = links.check_token(fake_token, KEY, now)
    
    assert outcome == "invalid"


def test_malformed_token_non_hex_signature_rejected():
    """A token with non-hexadecimal characters in signature returns 'invalid'."""
    now = int(time.time())
    expires_at = now + 3600
    # 64 characters but not all hex
    fake_token = f"EXP-0035.approve.{expires_at}." + "g" * 64
    
    outcome, claim_id, decision = links.check_token(fake_token, KEY, now)
    
    assert outcome == "invalid"


def test_empty_token_rejected():
    """An empty string returns 'invalid'."""
    outcome, claim_id, decision = links.check_token("", KEY, int(time.time()))
    
    assert outcome == "invalid"
    assert claim_id == ""
    assert decision == ""


def test_none_token_rejected():
    """None as token returns 'invalid'."""
    outcome, claim_id, decision = links.check_token(None, KEY, int(time.time()))
    
    assert outcome == "invalid"
    assert claim_id == ""
    assert decision == ""


def test_signature_uses_constant_time_comparison():
    """Verify that links.check_token uses hmac.compare_digest (constant-time comparison).
    
    This is a code review test - we verify the implementation uses hmac.compare_digest
    rather than == to prevent timing attacks. The actual test is reading links.py.
    """
    import inspect
    source = inspect.getsource(links.check_token)
    assert "hmac.compare_digest" in source, \
        "check_token must use hmac.compare_digest for constant-time signature comparison"
    assert "signature ==" not in source and "== signature" not in source, \
        "check_token must not use == for signature comparison (timing attack risk)"


def test_different_key_rejects_token():
    """A token signed with one key is rejected when verified with a different key."""
    now = int(time.time())
    expires_at = now + 3600
    key1 = b"first-key-32-bytes-for-test!"
    key2 = b"second-key-32-bytes-for-tst!"
    
    token = links.make_token("EXP-0035", "approve", expires_at, key1)
    outcome, claim_id, decision = links.check_token(token, key2, now)
    
    assert outcome == "invalid", "Token signed with key1 should be rejected when verified with key2"
    assert claim_id == ""
    assert decision == ""


def test_reject_decision_works():
    """The 'reject' decision works the same as 'approve' for signature purposes."""
    now = int(time.time())
    expires_at = now + 3600
    token = links.make_token("EXP-0035", "reject", expires_at, KEY)
    
    outcome, claim_id, decision = links.check_token(token, KEY, now)
    
    assert outcome == "ok"
    assert claim_id == "EXP-0035"
    assert decision == "reject"


def test_make_token_produces_consistent_signatures():
    """The same inputs always produce the same token (deterministic)."""
    expires_at = 1700000000
    token1 = links.make_token("EXP-0035", "approve", expires_at, KEY)
    token2 = links.make_token("EXP-0035", "approve", expires_at, KEY)
    
    assert token1 == token2, "make_token should be deterministic"


def test_make_token_format():
    """make_token produces the expected format: claim.decision.expiry.signature."""
    token = links.make_token("EXP-0035", "approve", 1700000000, KEY)
    parts = token.split(".")
    
    assert len(parts) == 4, "Token should have exactly 4 dot-separated parts"
    assert parts[0] == "EXP-0035"
    assert parts[1] == "approve"
    assert parts[2] == "1700000000"
    assert len(parts[3]) == 64, "Signature should be 64 hex characters"
    assert all(c in "0123456789abcdef" for c in parts[3]), "Signature should be lowercase hex"
