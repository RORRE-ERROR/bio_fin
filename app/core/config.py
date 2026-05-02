from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    FIREBASE_CREDENTIALS_PATH: str = "firebase-credentials.json"
    FIREBASE_DATABASE_URL: str = ""
    ZAI_API_KEY: str = ""
    ZAI_BASE_URL: str = "https://openrouter.ai/api/v1/chat/completions"
    ZAI_MODEL: str = "openrouter/free"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
