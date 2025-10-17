from typing import Any, Dict, Optional

class StripeMCPError(Exception):
    """Base error for all Stripe MCP operations."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

class SafetyGuardrailError(StripeMCPError):
    """Raised when an operation exceeds safety limits (e.g., max amount)."""
    pass

class ConfirmationRequiredError(StripeMCPError):
    """Raised when a destructive operation requires the second-step token."""
    def __init__(self, message: str, confirmation_token: str, summary: str):
        super().__init__(message, details={"token": confirmation_token, "summary": summary})
        self.confirmation_token = confirmation_token
        self.summary = summary

class ResourceNotFoundError(StripeMCPError):
    """Raised when a Stripe resource is not found."""
    pass

class AuthenticationError(StripeMCPError):
    """Raised on Stripe authentication failures."""
    pass

class RateLimitError(StripeMCPError):
    """Raised when hitting Stripe rate limits."""
    pass
