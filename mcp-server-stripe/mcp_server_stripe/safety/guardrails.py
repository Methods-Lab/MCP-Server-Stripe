from typing import Any, Dict
from mcp_server_stripe.config import settings
from mcp_server_stripe.errors import SafetyGuardrailError

def check_amount_guardrail(amount_cents: int):
    """Rejects operations exceeding the configured maximum amount."""
    if amount_cents > settings.STRIPE_MAX_AMOUNT_CENTS:
        limit_dollars = settings.STRIPE_MAX_AMOUNT_CENTS / 100
        requested_dollars = amount_cents / 100
        raise SafetyGuardrailError(
            f"Operation rejected: Amount ${requested_dollars:.2f} exceeds "
            f"safety limit of ${limit_dollars:.2f}. Escalation to human required."
        )

def validate_write_operation(tool_name: str, arguments: Dict[str, Any]):
    """Generic bucket for write-time sanity checks."""
    if "amount" in arguments:
        check_amount_guardrail(arguments["amount"])
