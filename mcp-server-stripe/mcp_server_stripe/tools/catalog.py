import stripe
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.catalog import CreateProductWithPriceInput, ProductOutput, ListProductsInput, ListProductsOutput
from mcp_server_stripe.stripe_client import client

class CreateProductWithPriceTool(BaseTool[CreateProductWithPriceInput, ProductOutput]):
    name = "create_product_with_price"
    description = "Create a product and an associated price in one call."
    side_effect = "write"
    input_schema = CreateProductWithPriceInput

    async def execute(self, input_data: CreateProductWithPriceInput) -> ProductOutput:
        try:
            # Create product
            product = stripe.Product.create(
                name=input_data.name,
                description=input_data.description
            )
            
            # Create price
            price_params = {
                "product": product.id,
                "unit_amount": input_data.amount,
                "currency": input_data.currency,
            }
            if input_data.interval:
                price_params["recurring"] = {"interval": input_data.interval}
                
            stripe.Price.create(**price_params)
            
            return ProductOutput(
                id=product.id,
                name=product.name,
                description=product.description,
                active=product.active,
                livemode=product.livemode
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class ListProductsTool(BaseTool[ListProductsInput, ListProductsOutput]):
    name = "list_products"
    description = "List products in the catalog."
    side_effect = "read"
    input_schema = ListProductsInput

    async def execute(self, input_data: ListProductsInput) -> ListProductsOutput:
        try:
            params = {"limit": input_data.limit}
            if input_data.active is not None:
                params["active"] = input_data.active
                
            products = stripe.Product.list(**params)
            
            return ListProductsOutput(
                data=[
                    ProductOutput(
                        id=p.id,
                        name=p.name,
                        description=p.description,
                        active=p.active,
                        livemode=p.livemode,
                        default_price=p.default_price
                    ) for p in products.data
                ],
                has_more=products.has_more
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
