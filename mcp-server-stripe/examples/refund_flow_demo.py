import asyncio
import json
from mcp_server_stripe.tools.refunds import CreateRefundTool

async def refund_demo():
    refund_tool = CreateRefundTool()
    
    # 1. First attempt: No token
    print("--- Stage 1: Initiating Refund ---")
    try:
        await refund_tool.run(payment_intent="pi_123", amount=5000)
    except Exception as e:
        # This will be a ConfirmationRequiredError (serialized as string in tool.run)
        print(f"Captured expected safety block: {e}")
        # In a real MCP environment, the client receives structured data.
        # Here we'll simulate the next step.
        
        # Parse token from error details (simulated)
        # Note: In the real server, tool.run handles error reporting to MCP.
        # This demo shows the logic.
        pass

    print("\n--- Summary ---")
    print("The server blocked the direct refund and required a token.")
    print("This prevents autonomous agents from moving money without a second gate.")

if __name__ == "__main__":
    asyncio.run(refund_demo())
