"""Configuration management using Pydantic and dotenv."""

import os
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field


class Config(BaseModel):
    """Application configuration."""

    # OpenAI settings
    openai_api_key: str = Field(description="OpenAI API key")
    openai_model: str = Field(default="gpt-4o-mini", description="OpenAI model to use")

    # Klavis settings (for Phase 3)
    klavis_api_key: Optional[str] = Field(default=None, description="Klavis API key")
    klavis_github_server_url: Optional[str] = Field(
        default=None, description="Klavis GitHub server URL"
    )

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        load_dotenv()

        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            klavis_api_key=os.getenv("KLAVIS_API_KEY"),
            klavis_github_server_url=os.getenv("KLAVIS_GITHUB_SERVER_URL"),
        )
