from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import BillModel
from app.schemas.bill import Bill


def get_bill_with_history(db: Session, bill_id: int) -> tuple[Bill, list[Bill]] | None:
    """Return the bill and all stored bills, or None if the bill does not exist."""
    db_bill = db.get(BillModel, bill_id)
    if db_bill is None:
        return None
    all_bills = [Bill.model_validate(b) for b in db.scalars(select(BillModel)).all()]
    return Bill.model_validate(db_bill), all_bills