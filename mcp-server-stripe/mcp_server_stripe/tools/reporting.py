import stripe
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.reporting import GetBalanceOutput, GetPayoutScheduleOutput
from mcp_server_stripe.stripe_client import client
from pydantic import BaseModel

class EmptyInput(BaseModel):
    pass

class GetBalanceTool(BaseTool[EmptyInput, GetBalanceOutput]):
    name = "get_balance"
    description = "Get the current Stripe balance."
    side_effect = "read"
    input_schema = EmptyInput

    async def execute(self, input_data: EmptyInput) -> GetBalanceOutput:
        try:
            balance = stripe.Balance.retrieve()
            return GetBalanceOutput(
                available=[dict(a) for a in balance.available],
                pending=[dict(p) for p in balance.pending]
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class GetPayoutScheduleTool(BaseTool[EmptyInput, GetPayoutScheduleOutput]):
    name = "get_payout_schedule"
    description = "Get the account payout schedule."
    side_effect = "read"
    input_schema = EmptyInput

    async def execute(self, input_data: EmptyInput) -> GetPayoutScheduleOutput:
        try:
            account = stripe.Account.retrieve()
            schedule = account.settings.payouts.schedule
            return GetPayoutScheduleOutput(
                delay_days=schedule.get("delay_days"),
                interval=schedule.interval,
                monthly_anchor=schedule.get("monthly_anchor"),
                weekly_anchor=schedule.get("weekly_anchor")
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
