import hashlib
import re
from typing import Any, Dict, List, Union

PII_PATTERNS = {
    "card_number": r"\b(?:\d[ -]*?){13,16}\b",
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "cvv": r"\b\d{3,4}\b",
}

def hash_pii(value: str) -> str:
    """Hashes PII values to protect data while allowing trace correlation."""
    if not value:
        return value
    return f"sha256:{hashlib.sha256(value.encode()).hexdigest()[:12]}..."

def redact_data(data: Union[Dict[str, Any], List[Any], str]) -> Any:
    """Recursively redacts PII from dictionaries, lists, or strings."""
    if isinstance(data, str):
        # Redact common patterns
        redacted = data
        for label, pattern in PII_PATTERNS.items():
            redacted = re.sub(pattern, lambda m: f"[REDACTED_{label.upper()}:{hash_pii(m.group())}]", redacted)
        return redacted
    
    if isinstance(data, dict):
        new_dict = {}
        for k, v in data.items():
            # Redact specific keys known to contain PII
            if k.lower() in ("email", "name", "phone", "address", "city", "state", "postal_code"):
                new_dict[k] = hash_pii(str(v)) if v else v
            else:
                new_dict[k] = redact_data(v)
        return new_dict
    
    if isinstance(data, list):
        return [redact_data(item) for item in data]
    
    return data
