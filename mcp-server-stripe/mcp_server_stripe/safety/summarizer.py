import os
from typing import Any, Dict, Optional
from openai import AsyncOpenAI
from mcp_server_stripe.config import settings

async def generate_human_summary(tool_name: str, arguments: Dict[str, Any]) -> str:
    """
    Uses DeepSeek API to generate a plain-English, high-stakes summary 
    of a destructive operation.
    """
    if not settings.DEEPSEEK_API_KEY:
        # Fallback to template if no API key
        amount = arguments.get("amount", "full")
        target = arguments.get("payment_intent") or arguments.get("subscription_id") or "resource"
        return f"Destructive operation: {tool_name} on {target} (Amount: {amount})"

    try:
        client = AsyncOpenAI(
            api_key=settings.DEEPSEEK_API_KEY.get_secret_value(),
            base_url=settings.DEEPSEEK_BASE_URL
        )
        
        prompt = (
            f"As a financial safety officer, summarize this Stripe operation in one clear, "
            f"plain-English sentence for a human to approve.\n"
            f"Tool: {tool_name}\n"
            f"Arguments: {arguments}\n"
            f"Focus on the financial impact and the specific resource affected."
        )

        response = await client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100
        )
        return response.choices[0].message.content or "Summary generation failed."
    except Exception as e:
        return f"Warning: Summary generation failed ({str(e)}). Manual review required for tool {tool_name}."
