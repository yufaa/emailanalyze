from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Email Analyzer"
    debug: bool = False

    database_url: str = "sqlite+aiosqlite:///./data/email_analyzer.db"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    email_provider: str = ""
    m365_client_id: str = ""
    m365_client_secret: str = ""
    m365_tenant_id: str = ""
    m365_user_email: str = ""
    gmail_credentials_path: str = ""

    polling_interval_seconds: int = 600
    max_emails_per_poll: int = 10

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
