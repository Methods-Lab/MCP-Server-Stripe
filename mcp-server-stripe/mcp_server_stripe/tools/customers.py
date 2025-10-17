import stripe
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.customers import (
    GetCustomerInput, CreateCustomerInput, UpdateCustomerInput, 
    SearchCustomersInput, CustomerOutput, SearchCustomersOutput
)
from mcp_server_stripe.stripe_client import client

class GetCustomerTool(BaseTool[GetCustomerInput, CustomerOutput]):
    name = "get_customer"
    description = "Retrieve details of a customer by their ID."
    side_effect = "read"
    input_schema = GetCustomerInput

    async def execute(self, input_data: GetCustomerInput) -> CustomerOutput:
        try:
            customer = stripe.Customer.retrieve(input_data.customer_id)
            return CustomerOutput(
                id=customer.id, email=customer.email, name=customer.name,
                currency=customer.currency, created=customer.created,
                metadata=dict(customer.metadata), livemode=customer.livemode
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class CreateCustomerTool(BaseTool[CreateCustomerInput, CustomerOutput]):
    name = "create_customer"
    description = "Create a new customer."
    side_effect = "write"
    input_schema = CreateCustomerInput

    async def execute(self, input_data: CreateCustomerInput) -> CustomerOutput:
        try:
            # Use idempotency key derived from arguments
            idempotency_key = self.generate_idempotency_key(input_data)
            
            customer = stripe.Customer.create(
                **input_data.model_dump(exclude_none=True),
                idempotency_key=idempotency_key
            )
            return CustomerOutput(
                id=customer.id, email=customer.email, name=customer.name,
                currency=customer.currency, created=customer.created,
                metadata=dict(customer.metadata), livemode=customer.livemode
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class UpdateCustomerTool(BaseTool[UpdateCustomerInput, CustomerOutput]):
    name = "update_customer"
    description = "Update an existing customer."
    side_effect = "write"
    input_schema = UpdateCustomerInput

    async def execute(self, input_data: UpdateCustomerInput) -> CustomerOutput:
        try:
            customer_id = input_data.customer_id
            update_data = input_data.model_dump(exclude={"customer_id"}, exclude_none=True)
            
            customer = stripe.Customer.modify(customer_id, **update_data)
            return CustomerOutput(
                id=customer.id, email=customer.email, name=customer.name,
                currency=customer.currency, created=customer.created,
                metadata=dict(customer.metadata), livemode=customer.livemode
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class SearchCustomersTool(BaseTool[SearchCustomersInput, SearchCustomersOutput]):
    name = "search_customers"
    description = "Search for customers using Stripe's search query language."
    side_effect = "read"
    input_schema = SearchCustomersInput

    async def execute(self, input_data: SearchCustomersInput) -> SearchCustomersOutput:
        try:
            results = stripe.Customer.search(query=input_data.query, limit=input_data.limit)
            return SearchCustomersOutput(
                data=[
                    CustomerOutput(
                        id=c.id, email=c.email, name=c.name,
                        currency=c.currency, created=c.created,
                        metadata=dict(c.metadata), livemode=c.livemode
                    ) for c in results.data
                ],
                has_more=results.has_more
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
