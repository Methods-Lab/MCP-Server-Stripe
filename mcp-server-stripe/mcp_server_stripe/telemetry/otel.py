import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from mcp_server_stripe.config import settings

def setup_otel():
    """Sets up OpenTelemetry tracing."""
    provider = TracerProvider()
    
    # In production, we'd use OTLPExporter. For this reference, console is fine.
    exporter = ConsoleSpanExporter()
    processor = BatchSpanProcessor(exporter)
    provider.add_span_processor(processor)
    
    trace.set_tracer_provider(provider)
    
    # Instrument HTTPX (used by stripe-python under the hood in newer versions)
    HTTPXClientInstrumentor().instrument()

tracer = trace.get_tracer("mcp-server-stripe")
