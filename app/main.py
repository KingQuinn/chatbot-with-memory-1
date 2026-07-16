from fastapi import FastAPI

from app.config import get_settings
from app.schemas import ChatRequest, ChatResponse
from app.prompts import build_system_prompt
from app.memory import recall, remember
from app.llm import generate_reply

app = FastAPI(title="Chatbot With Memory")


@app.get("/health")
def healthcheck() -> dict:
    settings = get_settings()
    return {"status": "ok", "qdrant_host": settings.qdrant_host, "qdrant_port": settings.qdrant_port}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    memory_context = recall(request.user_id, request.message)

    system_prompt = build_system_prompt()
    if memory_context:
        system_prompt += f"\n\nRelevant memories:\n{memory_context}"

    reply = generate_reply(system_prompt, request.message)
    remember(request.user_id, request.message, reply)

    return ChatResponse(reply=reply)