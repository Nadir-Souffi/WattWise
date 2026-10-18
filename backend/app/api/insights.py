from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import InsightCacheModel
from app.db.queries import get_bill_with_history
from app.schemas.insight import Insight
from app.services.analytics import analyze_bill
from app.services.insights import Language, explain_bill, insight_key
from app.services.llm import LLMError

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/{bill_id}", response_model=Insight)
def get_insight(
    bill_id: int,
    language: Language = "en",
    reduce_kwh: float = Query(100, ge=0, le=5000),
    db: Session = Depends(get_db),
):
    result = get_bill_with_history(db, bill_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    bill, all_bills = result

    analytics = analyze_bill(bill, all_bills, reduce_kwh)
    key = insight_key(bill, analytics, language)

    cached = db.scalar(select(InsightCacheModel).where(InsightCacheModel.prompt_hash == key))
    if cached:
        explanation = cached.explanation
    else:
        try:
            explanation = explain_bill(bill, analytics, language)
        except LLMError as e:
            raise HTTPException(status_code=502, detail=str(e)) from e
        db.add(InsightCacheModel(prompt_hash=key, explanation=explanation))
        db.commit()

    return Insight(bill_id=bill.id, language=language, explanation=explanation, analytics=analytics)