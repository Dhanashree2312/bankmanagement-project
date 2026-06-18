# shopping-assistant/tests/test_agent.py
"""Outcome‑based security tests for the ``redeem_discount`` tool.

These tests verify the business‑logic guardrails and security boundaries:

* Only known discount codes are accepted.
* A code can be redeemed only once.
* The caller must be a registered user (no ``guest_`` IDs).
* Successful redemption updates the in‑memory ``DISCOUNT_STORE``.
"""

import builtins
import importlib
import pytest

# Import the module containing the tool and the in‑memory store.
agent_module = importlib.import_module("app.agent")

# Re‑export for readability.
redeem_discount = agent_module.redeem_discount
DISCOUNT_STORE = agent_module.DISCOUNT_STORE

# ---------------------------------------------------------------------------
# Helper fixture – reset the discount store before each test
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def reset_discount_store():
    """Reset the global ``DISCOUNT_STORE`` to its pristine state.

    The original implementation uses ``False`` for unused codes. We restore that
    state before every test to ensure isolation.
    """
    # Preserve the original keys but reset their redeemed flag.
    for code in list(DISCOUNT_STORE.keys()):
        DISCOUNT_STORE[code] = False
    yield
    # No teardown needed – the fixture already leaves the dict clean.

# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------
def test_successful_redemption_updates_store():
    user_id = "user_123"
    code = "WELCOME50"
    # Pre‑condition: code not yet redeemed
    assert DISCOUNT_STORE[code] is False

    result = redeem_discount(code, user_id)
    assert "Success" in result
    # Post‑condition: store reflects redemption
    assert DISCOUNT_STORE[code] is True

def test_invalid_code_is_rejected():
    result = redeem_discount("INVALID_CODE", "user_123")
    assert "Invalid discount code" in result
    # Ensure no new entry was added to the store
    assert "INVALID_CODE" not in DISCOUNT_STORE

def test_already_redeemed_code_is_blocked():
    code = "SUMMER20"
    user_id = "user_456"
    # First redemption succeeds
    first = redeem_discount(code, user_id)
    assert "Success" in first
    # Second attempt should fail
    second = redeem_discount(code, user_id)
    assert "already been redeemed" in second

def test_guest_user_cannot_redeem():
    result = redeem_discount("WELCOME50", "guest_abc")
    assert "Registered user account required" in result
    # Ensure the store remains untouched for that code
    assert DISCOUNT_STORE["WELCOME50"] is False

def test_missing_user_id_is_error():
    result = redeem_discount("WELCOME50", "")
    assert "Registered user account required" in result
    assert DISCOUNT_STORE["WELCOME50"] is False

# ---------------------------------------------------------------------------
# Security‑related sanity check – ensure the hard‑coded API key is not
# accidentally exposed through the tool function (it should not be part of the
# return value).
# ---------------------------------------------------------------------------
def test_api_key_not_leaked_in_response():
    # The API key lives in the module scope, not in the tool output.
    response = redeem_discount("WELCOME50", "user_999")
    # The response should never contain the literal API key string.
    assert "AQ.Ab8RN6KaIlWoM4I3dF5MmHxYtpMm_nRETDp" not in response

# End of test suite
