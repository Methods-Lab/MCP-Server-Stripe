from mcp_server_stripe.safety.redaction import redact_data

def test_pii_redaction():
    data = {
        "name": "John Doe",
        "email": "john@example.com",
        "metadata": {
            "secret": "My card is 4242-4242-4242-4242",
        },
        "amount": 1000
    }
    
    redacted = redact_data(data)
    
    assert redacted["name"].startswith("sha256:")
    assert redacted["email"].startswith("sha256:")
    assert "[REDACTED_CARD_NUMBER:sha256:" in redacted["metadata"]["secret"]
    assert redacted["amount"] == 1000
