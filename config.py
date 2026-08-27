"""Configuration helpers for environment-backed application settings."""

import os


REQUIRED_ENVIRONMENT_VARIABLES = ("TAVILY_API_KEY", "GEMINI_API_KEY")
DEFAULT_ALLOWED_ORIGINS = ("http://localhost:8000", "http://127.0.0.1:8000")


def validate_required_environment() -> None:
    """Fail at startup with actionable guidance when credentials are missing."""
    missing = [
        name for name in REQUIRED_ENVIRONMENT_VARIABLES if not os.getenv(name, "").strip()
    ]
    if missing:
        variable_list = ", ".join(missing)
        raise RuntimeError(
            f"Missing required environment variable(s): {variable_list}. "
            "Copy .env.example to .env and provide valid values."
        )


def get_allowed_origins() -> list[str]:
    """Return explicitly configured browser origins, with safe local defaults."""
    configured = os.getenv("ALLOWED_ORIGINS", "")
    if not configured.strip():
        return list(DEFAULT_ALLOWED_ORIGINS)

    return [origin.strip() for origin in configured.split(",") if origin.strip()]
