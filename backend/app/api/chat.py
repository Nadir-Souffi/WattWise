from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import ChatMessageModel
from app.db.queries import get_bill_with_history
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse
from app.services.analytics import analyze_bill
from app.services.chat import answer_question
from app.services.insights import bill_facts
from app.services.knowledge import KnowledgeBase, load_index
from app.services.llm import LLMError

router = APIRouter(prefix="/chat", tags=["chat"])


@lru_cache(maxsize=1)
def get_knowledge_base() -> KnowledgeBase:
    try:
        return load_index()
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail="Knowledge base not built yet. Run build_index.py") from e


def bill_filter(bill_id: int | None):
    """Messages of one bill, or the general conversation when there is no bill."""
    if bill_id is None:
        return ChatMessageModel.bill_id.is_(None)
    return ChatMessageModel.bill_id == bill_id


@router.post("/", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    kb: KnowledgeBase = Depends(get_knowledge_base),
):
    bill_context = None
    if request.bill_id is not None:
        result = get_bill_with_history(db, request.bill_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Bill not found")
        bill, all_bills = result
        bill_context = bill_facts(bill, analyze_bill(bill, all_bills))

    try:
        reply = answer_question(request.question, kb, request.language, bill_context)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    # Saved only after a successful answer, so the history never has half a turn
    db.add_all(
        [
            ChatMessageModel(bill_id=request.bill_id, role="user", text=request.question),
            ChatMessageModel(
                bill_id=request.bill_id,
                role="assistant",
                text=reply.answer,
                sources=[s.model_dump() for s in reply.sources],
            ),
        ]
    )
    db.commit()
    return reply


@router.get("/history", response_model=list[ChatMessage])
def get_history(bill_id: int | None = None, db: Session = Depends(get_db)):
    query = select(ChatMessageModel).where(bill_filter(bill_id)).order_by(ChatMessageModel.id)
    return db.scalars(query).all()


@router.delete("/history", status_code=204)
def clear_history(bill_id: int | None = None, db: Session = Depends(get_db)):
    db.execute(delete(ChatMessageModel).where(bill_filter(bill_id)))
    db.commit()