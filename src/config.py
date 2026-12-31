from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    target_host: str = "https://httpbin.org"
    p95_threshold_ms: float = 800.0
    max_error_rate: float = 0.01  # 1%


settings = Settings()
