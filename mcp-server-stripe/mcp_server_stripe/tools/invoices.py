import stripe
from mcp_server_stripe.tools._base import BaseTool
from mcp_server_stripe.schemas.invoices import (
    CreateInvoiceInput, FinalizeInvoiceInput, 
    SendInvoiceInput, InvoiceOutput
)
from mcp_server_stripe.stripe_client import client

class CreateInvoiceTool(BaseTool[CreateInvoiceInput, InvoiceOutput]):
    name = "create_invoice"
    description = "Create a draft invoice for a customer."
    side_effect = "write"
    input_schema = CreateInvoiceInput

    async def execute(self, input_data: CreateInvoiceInput) -> InvoiceOutput:
        try:
            inv = stripe.Invoice.create(**input_data.model_dump(exclude_none=True))
            return InvoiceOutput(
                id=inv.id, customer=inv.customer, amount_due=inv.amount_due,
                amount_paid=inv.amount_paid, status=inv.status
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class FinalizeInvoiceTool(BaseTool[FinalizeInvoiceInput, InvoiceOutput]):
    name = "finalize_invoice"
    description = "Finalize a draft invoice."
    side_effect = "write"
    input_schema = FinalizeInvoiceInput

    async def execute(self, input_data: FinalizeInvoiceInput) -> InvoiceOutput:
        try:
            inv = stripe.Invoice.finalize_invoice(input_data.invoice_id)
            return InvoiceOutput(
                id=inv.id, customer=inv.customer, amount_due=inv.amount_due,
                amount_paid=inv.amount_paid, status=inv.status,
                hosted_invoice_url=inv.hosted_invoice_url,
                invoice_pdf=inv.invoice_pdf
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise

class SendInvoiceTool(BaseTool[SendInvoiceInput, InvoiceOutput]):
    name = "send_invoice"
    description = "Send a finalized invoice for payment."
    side_effect = "write"
    input_schema = SendInvoiceInput

    async def execute(self, input_data: SendInvoiceInput) -> InvoiceOutput:
        try:
            inv = stripe.Invoice.send_invoice(input_data.invoice_id)
            return InvoiceOutput(
                id=inv.id, customer=inv.customer, amount_due=inv.amount_due,
                amount_paid=inv.amount_paid, status=inv.status
            )
        except stripe.error.StripeError as e:
            await client.handle_stripe_error(e)
            raise
