from fastapi import APIRouter, HTTPException
from app.schemas.models import ChatRequest, ChatResponse
from app.services.llm_service import send_message_to_tutor, reset_chat_session

router = APIRouter(prefix="/chat", tags=["Chat Socrático"])


@router.post("/", response_model=ChatResponse)
def chat_with_tutor(request: ChatRequest):
    try:
        reply = send_message_to_tutor(request.session_id, request.message)
        return ChatResponse(session_id=request.session_id, reply=reply)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar la respuesta del tutor: {str(e)}",
        )


@router.delete("/{session_id}")
def reset_session(session_id: str):
    deleted = reset_chat_session(session_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró una sesión activa para '{session_id}'",
        )
    return {"status": "ok", "message": f"Sesión '{session_id}' reiniciada correctamente"}