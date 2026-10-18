from pydantic import BaseModel


class ExtractedTranche(BaseModel):
    tranche_number: int
    kwh: float
    unit_price: float


class ExtractedBill(BaseModel):
    """A DRAFT read from the image. Every field may be missing."""
    invoice_number: str | None
    year: int | None
    quarter: int | None
    invoice_date: str | None
    due_date: str | None
    old_index: float | None
    new_index: float | None
    kwh: float | None
    energy_amount_ht: float | None
    total_payable: float | None
    tranches: list[ExtractedTranche]


class ExtractionResult(BaseModel):
    bill: ExtractedBill
    warnings: list[str]