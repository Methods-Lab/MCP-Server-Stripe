import hashlib
import json
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Generic, Optional, Type, TypeVar
from pydantic import BaseModel
from mcp_server_stripe.telemetry.audit import audit_logger
from mcp_server_stripe.telemetry.otel import tracer

TInput = TypeVar("TInput", bound=BaseModel)
TOutput = TypeVar("TOutput", bound=BaseModel)

class BaseTool(ABC, Generic[TInput, TOutput]):
    name: str
    description: str
    side_effect: str  # "read" | "write" | "destructive"
    input_schema: Type[TInput]
    
    @abstractmethod
    async def execute(self, input_data: TInput) -> TOutput:
        pass

    def generate_idempotency_key(self, input_data: TInput) -> str:
        """Derives an idempotency key from arguments and current minute."""
        args_str = json.dumps(input_data.model_dump(), sort_keys=True)
        minute_bucket = datetime.utcnow().strftime("%Y-%m-%d-%H-%M")
        raw = f"{self.name}:{args_str}:{minute_bucket}"
        return hashlib.sha256(raw.encode()).hexdigest()

    async def run(self, **kwargs: Any) -> Dict[str, Any]:
        """Wrapper for tool execution with telemetry and error handling."""
        start_time = time.perf_counter()
        outcome = "success"
        error_msg = None
        stripe_req_id = None
        
        try:
            # Validate input
            input_obj = self.input_schema(**kwargs)
            
            # Execute within a span
            with tracer.start_as_current_span(self.name) as span:
                span.set_attribute("side_effect", self.side_effect)
                result = await self.execute(input_obj)
            
            # Return as dict for MCP
            return result.model_dump()
            
        except Exception as e:
            outcome = "failure"
            error_msg = str(e)
            raise e
        finally:
            latency = (time.perf_counter() - start_time) * 1000
            audit_logger.log_call(
                tool_name=self.name,
                arguments=kwargs,
                outcome=outcome,
                latency_ms=latency,
                error=error_msg
            )
