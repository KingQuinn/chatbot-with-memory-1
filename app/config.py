from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "mem0_assistant"

    ollama_base_url: str = "http://localhost:11434"
    ollama_llm_model: str = "llama3.1"
    ollama_embed_model: str = "nomic-embed-text"

    #model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def mem0_config(self) -> dict:
        return {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "host": self.qdrant_host,
                    "port": self.qdrant_port,
                    "collection_name": self.qdrant_collection_name,
                    "embedding_model_dims": 768,
                },
            },
            "embedder": {
                "provider": "ollama",
                "config": {
                    "model": self.ollama_embed_model,
                    "ollama_base_url": self.ollama_base_url,
                },
            },
            "llm": {
                "provider": "ollama",
                "config": {
                    "model": self.ollama_llm_model,
                    "ollama_base_url": self.ollama_base_url,
                },
            },
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
