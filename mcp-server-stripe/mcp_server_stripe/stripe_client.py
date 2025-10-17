import stripe
from mcp_server_stripe.config import settings
from mcp_server_stripe.errors import (
    AuthenticationError,
    ResourceNotFoundError,
    RateLimitError,
    StripeMCPError
)

# Initialize global stripe config
stripe.api_key = settings.STRIPE_API_KEY.get_secret_value()

class StripeClient:
    """Async wrapper for Stripe operations with error translation."""
    
    def __init__(self):
        # The stripe-python library handles its own async sessions if used correctly,
        # but for clarity in this server we use the async versions of resources.
        pass

    async def handle_stripe_error(self, e: stripe.error.StripeError):
        """Translates Stripe exceptions to our internal typed errors."""
        error_msg = str(e)
        if isinstance(e, stripe.error.AuthenticationError):
            raise AuthenticationError(error_msg)
        if isinstance(e, stripe.error.InvalidRequestError) and e.http_status == 404:
            raise ResourceNotFoundError(error_msg)
        if isinstance(e, stripe.error.RateLimitError):
            raise RateLimitError(error_msg)
        
        raise StripeMCPError(f"Stripe reported an error: {error_msg}", details={"code": getattr(e, "code", None)})

# Singleton client instance
client = StripeClient()
