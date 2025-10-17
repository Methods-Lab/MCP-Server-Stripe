import uuid
import time
from typing import Any, Dict, Optional
from cachetools import TTLCache
from mcp_server_stripe.errors import ConfirmationRequiredError
from mcp_server_stripe.safety.summarizer import generate_human_summary

# Store for pending operations requiring confirmation
# Key: token, Value: { "tool": str, "args": dict, "expiry": float }
confirmation_cache: TTLCache = TTLCache(maxsize=1000, ttl=60)

async def create_confirmation_token(tool_name: str, arguments: Dict[str, Any]) -> tuple[str, str]:
    """Generates a token and human summary for a pending destructive operation."""
    summary = await generate_human_summary(tool_name, arguments)
    token = f"conf_{uuid.uuid4().hex[:12]}"
    confirmation_cache[token] = {
        "tool": tool_name,
        "args": arguments,
        "summary": summary
    }
    return token, summary

def pop_confirmation(token: str) -> Optional[Dict[str, Any]]:
    """Retrieves and removes a confirmation token if valid."""
    return confirmation_cache.pop(token, None)
