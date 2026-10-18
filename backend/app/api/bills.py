from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import BillModel, TrancheModel
from app.schemas.bill import Bill, BillCreate

router = APIRouter(prefix="/bills", tags=["bills"])


@router.post("/", response_model=Bill, status_code=201)
def create_bill(bill: BillCreate, db: Session = Depends(get_db)):
    db_bill = BillModel(
        **bill.model_dump(exclude={"tranches"}),
        cost_per_kwh=round(bill.energy_amount_ht / bill.kwh, 4),
        tranches=[TrancheModel(**t.model_dump()) for t in bill.tranches],
    )
    db.add(db_bill)
    db.commit()
    db.refresh(db_bill)
    return db_bill


@router.get("/", response_model=list[Bill])
def list_bills(db: Session = Depends(get_db)):
    query = select(BillModel).order_by(BillModel.year, BillModel.quarter)
    return db.scalars(query).all()


@router.get("/{bill_id}", response_model=Bill)
def get_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.get(BillModel, bill_id)
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return bill