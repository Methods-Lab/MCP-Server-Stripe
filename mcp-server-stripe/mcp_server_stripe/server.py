import asyncio
import sys
from typing import Any, List
from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server.stdio import stdio_server

from mcp_server_stripe.tools.customers import (
    GetCustomerTool, CreateCustomerTool, UpdateCustomerTool, SearchCustomersTool
)
from mcp_server_stripe.tools.payments import (
    CreatePaymentIntentTool, ConfirmPaymentIntentTool, 
    CapturePaymentIntentTool, ListPaymentsTool
)
from mcp_server_stripe.tools.refunds import CreateRefundTool, GetRefundTool
from mcp_server_stripe.tools.subscriptions import (
    CreateSubscriptionTool, CancelSubscriptionTool, 
    UpdateSubscriptionTool, ListSubscriptionsTool
)
from mcp_server_stripe.tools.invoices import (
    CreateInvoiceTool, FinalizeInvoiceTool, SendInvoiceTool
)
from mcp_server_stripe.tools.catalog import (
    CreateProductWithPriceTool, ListProductsTool
)
from mcp_server_stripe.tools.reporting import (
    GetBalanceTool, GetPayoutScheduleTool
)
from mcp_server_stripe.telemetry.otel import setup_otel
from mcp_server_stripe.config import settings

# Initialize all 20 tools
TOOLS = [
    # Customers
    CreateCustomerTool(), GetCustomerTool(), SearchCustomersTool(), UpdateCustomerTool(),
    # Payments
    CreatePaymentIntentTool(), ConfirmPaymentIntentTool(), CapturePaymentIntentTool(), ListPaymentsTool(),
    # Refunds
    CreateRefundTool(), GetRefundTool(),
    # Subscriptions
    CreateSubscriptionTool(), CancelSubscriptionTool(), UpdateSubscriptionTool(), ListSubscriptionsTool(),
    # Invoices
    CreateInvoiceTool(), FinalizeInvoiceTool(), SendInvoiceTool(),
    # Catalog
    CreateProductWithPriceTool(), ListProductsTool(),
    # Reporting
    GetBalanceTool(), GetPayoutScheduleTool(),
]

app = Server("mcp-server-stripe")

@app.list_tools()
async def list_tools() -> List[types.Tool]:
    return [
        types.Tool(
            name=tool.name,
            description=tool.description,
            inputSchema=tool.input_schema.model_json_schema()
        )
        for tool in TOOLS
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[types.TextContent]:
    tool = next((t for t in TOOLS if t.name == name), None)
    if not tool:
        raise ValueError(f"Unknown tool: {name}")

    try:
        result = await tool.run(**arguments)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

async def main():
    # Setup Tracing
    setup_otel()

    if settings.is_live_mode:
        print("!!! WARNING: STRIPE MCP SERVER RUNNING IN LIVE MODE !!!", file=sys.stderr)
        print("All operations will affect real financial data.", file=sys.stderr)

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="mcp-server-stripe",
                server_version="0.1.0",
                capabilities=app.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
