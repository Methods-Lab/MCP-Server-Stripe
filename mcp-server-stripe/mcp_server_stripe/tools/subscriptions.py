import stripe
from typing import Any, List, Optional, Dict
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.subscriptions import (
    ListSubscriptionsInput, ListSubscriptionsOutput, SubscriptionOutput
)
from mcp_server_stripe.stripe_client import client
from mcp_server_stripe.safety.confirmation import create_confirmation_token, pop_confirmation
from mcp_server_stripe.errors import ConfirmationRequiredError
from pydantic import BaseModel, Field

class CreateSubscriptionInput(BaseModel):
    customer: str
    items: List[Dict[str, Any]] = Field(..., description="e.g. [{'price': 'price_123'}]")
    metadata: Optional[Dict[str, str]] = None

class CancelSubscriptionInput(BaseModel):
    subscription_id: str
    confirmation_token: Optional[str] = None

class UpdateSubscriptionInput(BaseModel):
    subscription_id: str
    metadata: Optional[Dict[str, str]] = None

class CreateSubscriptionTool(BaseTool[CreateSubscriptionInput, SubscriptionOutput]):
    name = "create_subscription"
    description = "Create a new subscription for a customer."
    side_effect = "write"
    input_schema = CreateSubscriptionInput

    async def execute(self, input_data: CreateSubscriptionInput) -> SubscriptionOutput:
        try:
            idempotency_key = self.generate_idempotency_key(input_data)
            s = stripe.Subscription.create(
                **input_data.model_dump(exclude_none=True),
                idempotency_key=idempotency_key
            )
            return SubscriptionOutput(
                id=s.id, customer=s.customer, status=s.status,
                current_period_end=s.current_period_end,
                plan_id=s.plan.id if s.plan else "N/A"
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class CancelSubscriptionTool(BaseTool[CancelSubscriptionInput, SubscriptionOutput]):
    name = "cancel_subscription"
    description = "Cancel a subscription. REQUIRES CONFIRMATION."
    side_effect = "destructive"
    input_schema = CancelSubscriptionInput

    async def execute(self, input_data: CancelSubscriptionInput) -> SubscriptionOutput:
        if not input_data.confirmation_token:
            token, summary = await create_confirmation_token(self.name, input_data.model_dump())
            raise ConfirmationRequiredError(
                message="Subscription cancellation is destructive.",
                confirmation_token=token,
                summary=summary
            )

        pending = pop_confirmation(input_data.confirmation_token)
        if not pending or pending["tool"] != self.name:
            raise ValueError("Invalid or expired confirmation token.")

        try:
            s = stripe.Subscription.cancel(input_data.subscription_id)
            return SubscriptionOutput(
                id=s.id, customer=s.customer, status=s.status,
                current_period_end=s.current_period_end,
                plan_id=s.plan.id if s.plan else "N/A"
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class UpdateSubscriptionTool(BaseTool[UpdateSubscriptionInput, SubscriptionOutput]):
    name = "update_subscription"
    description = "Update subscription metadata."
    side_effect = "write"
    input_schema = UpdateSubscriptionInput

    async def execute(self, input_data: UpdateSubscriptionInput) -> SubscriptionOutput:
        try:
            s = stripe.Subscription.modify(
                input_data.subscription_id,
                metadata=input_data.metadata
            )
            return SubscriptionOutput(
                id=s.id, customer=s.customer, status=s.status,
                current_period_end=s.current_period_end,
                plan_id=s.plan.id if s.plan else "N/A"
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class ListSubscriptionsTool(BaseTool[ListSubscriptionsInput, ListSubscriptionsOutput]):
    name = "list_subscriptions"
    description = "List customer subscriptions."
    side_effect = "read"
    input_schema = ListSubscriptionsInput

    async def execute(self, input_data: ListSubscriptionsInput) -> ListSubscriptionsOutput:
        try:
            params: Any = {"limit": input_data.limit}
            if input_data.customer:
                params["customer"] = input_data.customer
            if input_data.status:
                params["status"] = input_data.status
                
            subs = stripe.Subscription.list(**params)
            return ListSubscriptionsOutput(
                data=[
                    SubscriptionOutput(
                        id=s.id, customer=s.customer, status=s.status,
                        current_period_end=s.current_period_end,
                        plan_id=s.plan.id if s.plan else "N/A"
                    ) for s in subs.data
                ],
                has_more=subs.has_more
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
