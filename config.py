import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env")

    mongo_uri: str = "mongodb://localhost:27017/"
    db_name: str = "data_harvester_db"
    collection_name: str = "produtos"
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Scraping settings
    request_delay: float = 1.0  # seconds between requests
    max_retries: int = 3
    timeout: int = 10

settings = Settings()