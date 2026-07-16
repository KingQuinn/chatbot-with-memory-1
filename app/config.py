from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: SecretStr
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "mem0_assistant"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def mem0_config(self) -> dict:
        return {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "host": self.qdrant_host,
                    "port": self.qdrant_port,
                    "collection_name": self.qdrant_collection_name,
                },
            }
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()