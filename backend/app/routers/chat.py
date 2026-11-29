from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ai.chatbot import responder_pregunta
from app.database import get_db

router = APIRouter(prefix="/chat", tags=["Chatbot IA"])


class ChatRequest(BaseModel):
    pregunta: str = Field(..., min_length=1, max_length=500)


class ChatResponse(BaseModel):
    respuesta: str
    tools_usadas: list[str]
    resumen_resultados: list[dict[str, Any]]


@router.post("", response_model=ChatResponse)
def chat_endpoint(data: ChatRequest, db: Session = Depends(get_db)):
    return responder_pregunta(db, data.pregunta)
