import stripe
from typing import Any, Dict
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.payments import (
    CreatePaymentIntentInput, ConfirmPaymentIntentInput, 
    CapturePaymentIntentInput, ListPaymentsInput, 
    ListPaymentsOutput, PaymentOutput
)
from mcp_server_stripe.stripe_client import client
from mcp_server_stripe.safety.guardrails import check_amount_guardrail

class CreatePaymentIntentTool(BaseTool[CreatePaymentIntentInput, PaymentOutput]):
    name = "create_payment_intent"
    description = "Create a new payment intent. Subject to amount guardrails."
    side_effect = "write"
    input_schema = CreatePaymentIntentInput

    async def execute(self, input_data: CreatePaymentIntentInput) -> PaymentOutput:
        # Safety check
        check_amount_guardrail(input_data.amount)
        
        try:
            idempotency_key = self.generate_idempotency_key(input_data)
            pi = stripe.PaymentIntent.create(
                **input_data.model_dump(exclude_none=True),
                idempotency_key=idempotency_key
            )
            return PaymentOutput(
                id=pi.id, amount=pi.amount, currency=pi.currency,
                status=pi.status, customer=pi.customer,
                description=pi.description, created=pi.created,
                client_secret=pi.client_secret
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class ConfirmPaymentIntentTool(BaseTool[ConfirmPaymentIntentInput, PaymentOutput]):
    name = "confirm_payment_intent"
    description = "Confirm a payment intent."
    side_effect = "write"
    input_schema = ConfirmPaymentIntentInput

    async def execute(self, input_data: ConfirmPaymentIntentInput) -> PaymentOutput:
        try:
            pi = stripe.PaymentIntent.confirm(
                input_data.payment_intent_id,
                payment_method=input_data.payment_method
            )
            return PaymentOutput(
                id=pi.id, amount=pi.amount, currency=pi.currency,
                status=pi.status, customer=pi.customer,
                description=pi.description, created=pi.created
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class CapturePaymentIntentTool(BaseTool[CapturePaymentIntentInput, PaymentOutput]):
    name = "capture_payment_intent"
    description = "Capture an authorized payment intent."
    side_effect = "write"
    input_schema = CapturePaymentIntentInput

    async def execute(self, input_data: CapturePaymentIntentInput) -> PaymentOutput:
        try:
            params = {}
            if input_data.amount_to_capture:
                params["amount_to_capture"] = input_data.amount_to_capture
                
            pi = stripe.PaymentIntent.capture(input_data.payment_intent_id, **params)
            return PaymentOutput(
                id=pi.id, amount=pi.amount, currency=pi.currency,
                status=pi.status, customer=pi.customer,
                description=pi.description, created=pi.created
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class ListPaymentsTool(BaseTool[ListPaymentsInput, ListPaymentsOutput]):
    name = "list_payments"
    description = "List recent payment intents."
    side_effect = "read"
    input_schema = ListPaymentsInput

    async def execute(self, input_data: ListPaymentsInput) -> ListPaymentsOutput:
        try:
            params: Any = {"limit": input_data.limit}
            if input_data.customer:
                params["customer"] = input_data.customer
            if input_data.starting_after:
                params["starting_after"] = input_data.starting_after
                
            payments = stripe.PaymentIntent.list(**params)
            return ListPaymentsOutput(
                data=[
                    PaymentOutput(
                        id=p.id, amount=p.amount, currency=p.currency,
                        status=p.status, customer=p.customer,
                        description=p.description, created=p.created
                    ) for p in payments.data
                ],
                has_more=payments.has_more
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
