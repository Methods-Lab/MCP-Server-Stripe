import pytest
import stripe
from mcp_server_stripe.config import settings

@pytest.fixture(autouse=True)
def setup_stripe_mock():
    # In a real CI, we'd point this to a stripe-mock container
    # For local tests, we just ensure we're in test mode
    stripe.api_key = "sk_test_mock_key"
    yield
