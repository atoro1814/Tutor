from google import genai
from google.genai import types
from app.core.config import GEMINI_API_KEY
from app.core.prompts import SOCRATIC_SYSTEM_PROMPT
from app.services.rag_service import search_relevant_context

client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-3.5-flash-lite"

# Almacenamiento temporal en memoria (para el MVP)
chat_sessions = {}


def get_or_create_chat_session(session_id: str):
    if session_id not in chat_sessions:
        chat_sessions[session_id] = client.chats.create(
            model=MODEL_NAME,
            config=types.GenerateContentConfig(
                system_instruction=SOCRATIC_SYSTEM_PROMPT,
                temperature=0.4,
            ),
        )
    return chat_sessions[session_id]


def send_message_to_tutor(session_id: str, message: str) -> str:
    chat = get_or_create_chat_session(session_id)

    # 1. Buscar fragmentos relevantes en ChromaDB
    context_chunks = search_relevant_context(message, n_results=3)

    # 2. Si hay material del curso, inyectarlo junto a la pregunta del alumno
    if context_chunks:
        context_text = "\n\n---\n\n".join(context_chunks)
        prompt_with_context = (
            "MATERIAL DEL CURSO (usa esto como referencia principal para guiar al estudiante "
            "sin revelar la respuesta final):\n"
            f"{context_text}\n\n"
            f"MENSAJE DEL ESTUDIANTE:\n{message}"
        )
    else:
        prompt_with_context = message

    response = chat.send_message(prompt_with_context)
    return response.text


def reset_chat_session(session_id: str) -> bool:
    if session_id in chat_sessions:
        del chat_sessions[session_id]
        return True
    return False