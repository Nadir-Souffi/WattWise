from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.queries import get_bill_with_history
from app.schemas.analytics import BillAnalytics
from app.services.analytics import analyze_bill

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/{bill_id}", response_model=BillAnalytics)
def get_analytics(
    bill_id: int,
    reduce_kwh: float = Query(100, ge=0, le=5000),
    db: Session = Depends(get_db),
):
    result = get_bill_with_history(db, bill_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    bill, all_bills = result
    return analyze_bill(bill, all_bills, reduce_kwh)