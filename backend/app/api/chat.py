from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.queries import get_bill_with_history
from app.schemas.chat import ChatRequest, ChatResponse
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
        return answer_question(request.question, kb, request.language, bill_context)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e