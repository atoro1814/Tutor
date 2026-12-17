from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="ID único de la conversación o alumno")
    message: str = Field(..., min_length=1, description="Mensaje del estudiante")


class ChatResponse(BaseModel):
    session_id: str
    reply: str