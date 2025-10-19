from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    WAPI_URL: str
    WAPI_KEY: str

    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHAT_ID: str

    SUPABASE_URL: str
    SUPABASE_SERVICE_ROLE_KEY: str

    PAYMENT_WEBHOOK_SECRET: str
    PUBLIC_BASE_URL: str
    PUBLIC_TICKET_URL: str

    class Config:
        env_file = ".env"


settings = Settings()  # type: ignore[call-arg]


