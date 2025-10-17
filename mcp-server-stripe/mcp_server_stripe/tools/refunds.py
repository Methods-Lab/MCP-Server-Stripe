import stripe
from typing import Any, Dict
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.refunds import CreateRefundInput, RefundOutput
from mcp_server_stripe.stripe_client import client
from mcp_server_stripe.safety.confirmation import create_confirmation_token, pop_confirmation
from mcp_server_stripe.errors import ConfirmationRequiredError
from pydantic import BaseModel, Field

class GetRefundInput(BaseModel):
    refund_id: str

class CreateRefundTool(BaseTool[CreateRefundInput, RefundOutput]):
    name = "create_refund"
    description = "Create a refund for a payment intent. REQUIRES CONFIRMATION."
    side_effect = "destructive"
    input_schema = CreateRefundInput

    async def execute(self, input_data: CreateRefundInput) -> RefundOutput:
        if not input_data.confirmation_token:
            token, summary = await create_confirmation_token(
                self.name,
                input_data.model_dump(exclude_none=True)
            )
            raise ConfirmationRequiredError(
                message="This is a destructive operation. Please confirm to proceed.",
                confirmation_token=token,
                summary=summary
            )

        pending = pop_confirmation(input_data.confirmation_token)
        if not pending or pending["tool"] != self.name:
            raise ValueError("Invalid or expired confirmation token.")

        try:
            params: Dict[str, Any] = {"payment_intent": input_data.payment_intent}
            if input_data.amount: params["amount"] = input_data.amount
            if input_data.reason: params["reason"] = input_data.reason

            idempotency_key = f"refund_{input_data.payment_intent}_{input_data.amount}"
            refund = stripe.Refund.create(**params, idempotency_key=idempotency_key)
            return RefundOutput(
                id=refund.id, amount=refund.amount, currency=refund.currency,
                status=refund.status, payment_intent=refund.payment_intent, created=refund.created
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class GetRefundTool(BaseTool[GetRefundInput, RefundOutput]):
    name = "get_refund"
    description = "Retrieve details of a specific refund."
    side_effect = "read"
    input_schema = GetRefundInput

    async def execute(self, input_data: GetRefundInput) -> RefundOutput:
        try:
            r = stripe.Refund.retrieve(input_data.refund_id)
            return RefundOutput(
                id=r.id, amount=r.amount, currency=r.currency,
                status=r.status, payment_intent=r.payment_intent, created=r.created
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
