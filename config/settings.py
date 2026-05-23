from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration via environment variables."""

    APP_NAME: str = "MiMo Real Estate Intelligence Engine"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # MiMo LLM
    MIMO_API_URL: str = "https://api.nousresearch.com/v1"
    MIMO_API_KEY: str = ""
    MIMO_MODEL: str = "mimo-v2.5-pro"

    # Pipeline
    MAX_PIPELINE_AGENTS: int = 7
    PIPELINE_TIMEOUT: int = 120

    # Database (optional)
    DATABASE_URL: str = "sqlite:///./real_estate.db"

    model_config = {"env_prefix": "MRE_", "env_file": ".env"}


settings = Settings()
