"""Servidor web do agente de IA de treino e vida fit."""

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

import agent  # noqa: E402 - precisa carregar o .env antes de importar

app = FastAPI(title="Agente Fitness")


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    sources: list[str]


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    session_id = request.session_id.strip()
    message = request.message.strip()
    if not session_id or not message:
        return ChatResponse(
            reply="Mensagem vazia. Digite algo para conversar com o agente.",
            sources=[],
        )
    result = agent.ask(session_id, message)
    return ChatResponse(**result)


app.mount("/", StaticFiles(directory="static", html=True), name="static")
