from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from fastapi.openapi.models import OpenAPI
from pydantic import BaseModel, SecretStr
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


class ChatRequest(BaseModel):
    user_id: str
    message: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    reply: str

openai_client= OpenAPI()
memory= Memory.from_config(get_settings(mem0_config))

PROMPTS_FILE = Path(__file__).resolve().parent.parent / "prompts.md"

BASE_SYSTEM_PROMPT = (
    "You are a helpful AI productivity assistant with access to a memory store. "
    "Ensure all responses are grounded."
)


@lru_cache
def load_prompt_file() -> str:
    return PROMPTS_FILE.read_text(encoding="utf-8").strip()


def build_system_prompt() -> str:
    prompt_file_content = load_prompt_file()
    if not prompt_file_content:
        return BASE_SYSTEM_PROMPT

    return (
        f"{BASE_SYSTEM_PROMPT}\n\n"
        "Additional instructions from prompts.md:\n"
        f"{prompt_file_content}"
    )



app = FastAPI(title="Chatbot With Memory")


@app.get("/health")
def healthcheck() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "qdrant_host": settings.qdrant_host,
        "qdrant_port": settings.qdrant_port,
        "prompt_file": str(PROMPTS_FILE),
    }

@app.post("/chat", response_model= ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    system_prompt = build_system_prompt()
    user_message = request.message

    messages= {{"role":"system", "content":system_prompt}, 
                {"role":"user", "content": user_message}}

    response= openai_client.chat.completions.create(
        model= "gpt-4o-mini", message=messages
    )

    agent_response= response.choices[0].messages.content
    messages.append({"role":"agent", "content":agent_response})

def chat_with_memory(message: str, user_id: str= "default_user") -> str :
    save_memory= memory.search( query=message, user_id=user_id, limit=1)
    #memory_str ="\n".join(f"f-{entry["memory"]}") for entry in save_memory["results"]

    

