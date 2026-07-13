import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.chat import ChatMessageRead, ChatRequest, ChatResponse
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/agent", response_model=ChatResponse)
async def chat_with_agent(payload: ChatRequest, db: AsyncSession = Depends(get_db)):
    return await chat_service.run_chat_turn(db, payload.session_id, payload.rep_id, payload.message)


@router.get("/{session_id}/history", response_model=list[ChatMessageRead])
async def get_chat_history(session_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await chat_service.get_history(db, session_id)
