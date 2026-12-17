from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Kautilya"
    database_url: str = "sqlite:///./kautilya.db"
    debug: bool = False


settings = Settings()