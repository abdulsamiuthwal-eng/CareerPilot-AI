from pathlib import Path
from typing import List, Optional

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    APP_NAME: str = "CareerPilot AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=True)
    ENVIRONMENT: str = Field(default="dev")
    LOG_LEVEL: str = Field(default="INFO")

    # Database - Primary
    DATABASE_URL: str = Field(default="postgresql+asyncpg://user:pass@localhost:5432/careerpilot")
    DATABASE_URL_SYNC: str = Field(default="postgresql://user:pass@localhost:5432/careerpilot")
    DATABASE_READ_URL: Optional[str] = Field(default=None)

    # Database Pool
    DB_POOL_SIZE: int = 20
    DB_POOL_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800
    DB_ECHO: bool = False
    DB_ECHO_POOL: bool = False

    # Database Performance
    DB_SLOW_QUERY_THRESHOLD_MS: int = 500
    DB_STATEMENT_TIMEOUT_MS: int = 30000
    DB_IDLE_IN_TRANSACTION_TIMEOUT_MS: int = 60000

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_SESSION_URL: Optional[str] = None
    REDIS_CACHE_URL: Optional[str] = None
    REDIS_QUEUE_URL: Optional[str] = None
    REDIS_POOL_SIZE: int = 10
    REDIS_SOCKET_TIMEOUT: int = 5
    REDIS_RETRY_COUNT: int = 3

    # ChromaDB
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    CHROMA_COLLECTION_DEFAULT: str = "careerpilot_vectors"
    CHROMA_EMBEDDING_FUNCTION: str = "sentence-transformers/all-MiniLM-L6-v2"

    # JWT
    JWT_SECRET_KEY: str = Field(default="")
    JWT_SECRET_KEY_FILE: Optional[str] = None
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    VERIFICATION_TOKEN_EXPIRE_HOURS: int = 24
    PASSWORD_RESET_TOKEN_EXPIRE_HOURS: int = 1

    # Security
    BCRYPT_ROUNDS: int = 12
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    ENCRYPTION_KEY: str = Field(default="")
    ENCRYPTION_KEY_FILE: Optional[str] = None

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    LOGIN_RATE_LIMIT: str = "5/minute"
    REGISTER_RATE_LIMIT: str = "2/minute"
    AI_RATE_LIMIT: str = "30/minute"
    API_RATE_LIMIT: str = "100/minute"

    # Email
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "noreply@careerpilot.ai"

    # OAuth
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    LINKEDIN_CLIENT_ID: str = ""
    LINKEDIN_CLIENT_SECRET: str = ""
    MICROSOFT_CLIENT_ID: str = ""
    MICROSOFT_CLIENT_SECRET: str = ""

    # Account Security
    MAX_LOGIN_ATTEMPTS: int = 5
    ACCOUNT_LOCKOUT_MINUTES: int = 15
    SESSION_TIMEOUT_MINUTES: int = 60

    # AI / LLM Providers
    AI_DEFAULT_PROVIDER: str = "groq"
    AI_DEFAULT_MODEL: str = "llama3-70b-8192"
    AI_MAX_TOKENS: int = 4096
    AI_TEMPERATURE: float = 0.7
    AI_CACHE_ENABLED: bool = True
    AI_CACHE_TTL_SECONDS: int = 3600

    # Groq
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama3-70b-8192"

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_ORG_ID: str = ""

    # Anthropic
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-3-opus-20240229"

    # Google Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-pro"

    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_KEY: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = ""
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"

    # Ollama (Local)
    OLLAMA_ENDPOINT: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    # Data Retention (days)
    RETENTION_TEMP_FILES_DAYS: int = 7
    RETENTION_LOGS_DAYS: int = 90
    RETENTION_AI_HISTORY_DAYS: int = 365
    RETENTION_CONVERSATION_DAYS: int = 180
    RETENTION_SESSIONS_DAYS: int = 90
    RETENTION_AUDIT_DAYS: int = 730
    RETENTION_ANALYTICS_DAYS: int = 730
    RETENTION_DELETED_ACCOUNTS_DAYS: int = 30
    RETENTION_EXPIRED_TOKENS_DAYS: int = 7

    # Backup
    BACKUP_ENABLED: bool = True
    BACKUP_SCHEDULE_CRON: str = "0 2 * * *"
    BACKUP_RETENTION_DAYS: int = 30
    BACKUP_PATH: str = "/var/backups/careerpilot"

    # Monitoring
    MONITORING_ENABLED: bool = True
    MONITORING_SLOW_QUERY_LOG: bool = True
    MONITORING_CONNECTION_STATS: bool = True

    model_config = {"env_file": ".env", "case_sensitive": True}

    @model_validator(mode="after")
    def load_secret_files(self):
        for secret_name in ("JWT_SECRET_KEY", "ENCRYPTION_KEY"):
            secret_file = getattr(self, f"{secret_name}_FILE")
            if not secret_file:
                continue
            try:
                secret_value = Path(secret_file).read_text(encoding="utf-8").strip()
            except OSError as exc:
                raise ValueError(
                    f"Unable to read {secret_name} from its configured secret file"
                ) from exc
            if not secret_value:
                raise ValueError(f"{secret_name} secret file is empty")
            setattr(self, secret_name, secret_value)
        return self


settings = Settings()


def validate_startup_configuration(config: Settings = settings) -> None:
    if (
        config.ENVIRONMENT.strip().casefold() not in {"prod", "production"}
        and config.DEBUG
    ):
        return

    secret = config.JWT_SECRET_KEY
    placeholders = {
        "change-me-in-production",
        "your-super-secret-key-change-in-production",
        "secret",
        "changeme",
        "password",
    }
    if (
        len(secret.encode("utf-8")) < 32
        or len(set(secret)) < 8
        or secret.casefold() in placeholders
    ):
        raise ValueError(
            "Production requires JWT_SECRET_KEY to contain at least 32 bytes "
            "of non-placeholder secret material"
        )
