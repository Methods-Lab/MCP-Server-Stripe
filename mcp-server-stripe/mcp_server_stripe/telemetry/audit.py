import json
import logging
import time
from datetime import datetime
from typing import Any, Dict, Optional
from mcp_server_stripe.config import settings
from mcp_server_stripe.safety.redaction import redact_data

class AuditLogger:
    def __init__(self, path: str = settings.AUDIT_LOG_PATH):
        self.path = path
        self.logger = logging.getLogger("audit")
        self.logger.setLevel(logging.INFO)
        
        # Ensure file handler is set up
        handler = logging.FileHandler(self.path)
        self.logger.addHandler(handler)

    def log_call(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        outcome: str,
        latency_ms: float,
        stripe_request_id: Optional[str] = None,
        caller_identity: str = "llm-agent",
        error: Optional[str] = None
    ) -> None:
        """Writes a JSONL line to the audit log."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "tool": tool_name,
            "args_redacted": redact_data(arguments),
            "outcome": outcome,
            "latency_ms": round(latency_ms, 2),
            "stripe_request_id": stripe_request_id,
            "caller": caller_identity,
            "error": error
        }
        
        with open(self.path, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

audit_logger = AuditLogger()
