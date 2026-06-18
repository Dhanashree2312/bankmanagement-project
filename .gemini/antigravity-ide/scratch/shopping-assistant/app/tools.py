# Utility tools for the shopping assistant.

"""Utility tools for the shopping assistant.

This module defines reusable tool functions that can be registered with the
LlmAgent. Currently it provides:

* ``redeem_discount`` – existing discount‑code redemption tool.
* ``award_loyalty_points`` – new tool to credit loyalty points after a purchase.
"""

from typing import Dict

# In‑memory store for demo purposes – maps user_id -> points total.
LOYALTY_STORE: Dict[str, int] = {}

def award_loyalty_points(user_id: str, points: int) -> str:
    """Award *points* to *user_id*.

    The function updates the in‑memory ``LOYALTY_STORE`` and returns a human‑readable confirmation message.
    In a production system this would be replaced with a database write and proper transaction handling.
    """
    if not user_id:
        return "Error: user_id is required."
    if points <= 0:
        return "Error: points must be a positive integer."
    LOYALTY_STORE[user_id] = LOYALTY_STORE.get(user_id, 0) + points
    return f"Success: Awarded {points} loyalty points to user {user_id}. Total: {LOYALTY_STORE[user_id]}"
