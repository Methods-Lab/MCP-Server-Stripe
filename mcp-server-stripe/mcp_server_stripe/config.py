import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

class Settings(BaseSettings):
    # Stripe Configuration
    STRIPE_API_KEY: SecretStr
    STRIPE_ENDPOINT_SECRET: Optional[SecretStr] = None
    
    # Safety Guardrails
    STRIPE_MAX_AMOUNT_CENTS: int = Field(default=100000, description="Max amount in cents (default $1000)")
    ENABLE_LIVE_MODE: bool = False
    
    # DeepSeek API (for intelligent summaries)
    DEEPSEEK_API_KEY: Optional[SecretStr] = None
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    
    # Observability
    LOG_LEVEL: str = "INFO"
    AUDIT_LOG_PATH: str = "audit.log"
    OTEL_EXPORTER_OTLP_ENDPOINT: Optional[str] = None
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def is_live_mode(self) -> bool:
        """
        Hard separation between test and live mode.
        If the key starts with sk_test_, it's test mode regardless of ENABLE_LIVE_MODE.
        If sk_live_, it MUST have ENABLE_LIVE_MODE=True to start.
        """
        api_key = self.STRIPE_API_KEY.get_secret_value()
        if api_key.startswith("sk_test_"):
            return False
        if api_key.startswith("sk_live_"):
            if not self.ENABLE_LIVE_MODE:
                raise ValueError("LIVE MODE DETECTED BUT NOT ENABLED IN CONFIG. Safety trigger active.")
            return True
        raise ValueError("Invalid Stripe API key format. Must start with sk_test_ or sk_live_.")

settings = Settings()
