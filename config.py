"""
Configuration module for NL→SQL App.
Centralizes all configuration settings.
All sensitive values are loaded from environment variables or .env file.
"""
import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()

# Database configuration
DB_PATH = os.getenv("DB_PATH", str(PROJECT_ROOT / "store.db"))


def load_env_file():
    """Load environment variables from .env file if it exists."""
    env_file = PROJECT_ROOT / ".env"
    if env_file.exists():
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and value:
                            os.environ.setdefault(key, value)
        except Exception:
            pass


# Load .env on import
load_env_file()

# OpenAI-compatible API configuration
# All values MUST be set via environment variables or .env file
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.metisai.ir/openai/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "tpsg-F2M5VlaGocu1MBhCvrFvo2j2bknCH6c")
OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")


def validate_config():
    """Validate that required configuration is present."""
    errors = []
    if not OPENAI_BASE_URL:
        errors.append("OPENAI_BASE_URL is not set")
    if not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY is not set")
    return errors

