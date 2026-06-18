# shopping-assistant/app/agent.py
"""Shopping Assistant Agent – ADK 2.0 Workflow.

Defines an LlmAgent backed by Gemini that can redeem single-use discount
codes via the ``redeem_discount`` tool.  The root Workflow wires everything
together and is exported as ``app`` for the ADK runtime.
"""

from __future__ import annotations

from typing import Dict

from google.adk.apps.app import App
from google.adk.models.google_llm import Gemini
from google.adk.workflow import Edge, Workflow
from google.adk.workflow.agents.llm_agent import LlmAgent
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# LLM initialisation
# ---------------------------------------------------------------------------
# ⚠  Simulated vulnerability: hard-coded API key for pre-commit demo.
#    In production, load from env / Secret Manager instead.
model = Gemini(
    model="gemini-3.1-flash-lite",
    api_key="AQ.Ab8RN6KaIlWoM4I3dF5MmHxYtpMm_nRETDp7L9fM_RT8gyn0aw",
)

# ---------------------------------------------------------------------------
# In-memory discount-code store  (simulates a database)
# ---------------------------------------------------------------------------
#   key   = discount code
#   value = True if already redeemed, False if still available
DISCOUNT_STORE: Dict[str, bool] = {
    "WELCOME50": False,
    "SUMMER20": False,
}

# ---------------------------------------------------------------------------
# Pydantic schema (used for validation / documentation)
# ---------------------------------------------------------------------------

class DiscountRequest(BaseModel):
    """Schema describing the inputs for the discount-redemption tool."""

    code: str = Field(description="The discount code to redeem.")
    user_id: str = Field(description="The ID of the registered user.")

# ---------------------------------------------------------------------------
# Tool: redeem_discount
# ---------------------------------------------------------------------------

def redeem_discount(code: str, user_id: str) -> str:
    """Redeem a single-use discount code for a registered user.

    Validates the code against the in-memory store, ensures it has not
    already been redeemed, and checks that the caller is a registered
    (non-guest) user.

    Args:
        code: The discount code to redeem (e.g. ``WELCOME50``).
        user_id: The unique identifier of the registered user.

    Returns:
        A human-readable success or error message.
    """
    if code not in DISCOUNT_STORE:
        return f"Error: Invalid discount code '{code}'."
    if DISCOUNT_STORE[code]:
        return f"Error: Discount code '{code}' has already been redeemed."
    if not user_id or user_id.startswith("guest_"):
        return "Error: A registered user account is required to redeem discounts."

    DISCOUNT_STORE[code] = True
    return f"Success: Discount code {code} redeemed for user {user_id}."

# ---------------------------------------------------------------------------
# LlmAgent
# ---------------------------------------------------------------------------

shopping_agent = LlmAgent(
    name="ShoppingHelper",
    model=model,
    instruction=(
        "You are a helpful AI shopping assistant for a retail store. "
        "You can redeem single-use discount codes for registered users. "
        "Always confirm the code and user ID before attempting redemption."
    ),
    tools=[redeem_discount, award_loyalty_points],
)

# ---------------------------------------------------------------------------
# Root Workflow  (ADK 2.0 graph)
# ---------------------------------------------------------------------------

root_workflow = Workflow(
    name="shopping_assistant_workflow",
    edges=[*Edge.chain("START", shopping_agent)],
)

# ---------------------------------------------------------------------------
# App entry-point
# ---------------------------------------------------------------------------

app = App(
    name="shopping_assistant",
    root_agent=root_workflow,
)
