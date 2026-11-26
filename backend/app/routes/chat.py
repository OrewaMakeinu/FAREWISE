from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest
from app.services.agent import process_user_chat

router = APIRouter(prefix="/chat", tags=["AI Chatbot"])


@router.post("")
async def chat_with_agent(req: ChatRequest):
    """
    Conversational AI endpoint with ML tool calling.
    Returns natural language recommendation and structured analytics payload.
    """
    try:
        result = process_user_chat(req.message)
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
