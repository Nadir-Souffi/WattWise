from pydantic import BaseModel


class TrancheShare(BaseModel):
    tranche_number: int
    kwh: float
    unit_price: float
    cost: float
    share_of_cost: float        # percentage of the electricity amount


class Comparison(BaseModel):
    label: str                  # e.g. "previous quarter (Q3 2024)"
    kwh_change_pct: float
    cost_change_pct: float


class SavingsEstimate(BaseModel):
    reduce_kwh: float
    saving_ht: float            # before tax
    new_cost_ht: float


class BillAnalytics(BaseModel):
    bill_id: int
    average_price_per_kwh: float
    marginal_price_per_kwh: float | None
    tranches: list[TrancheShare]
    comparisons: list[Comparison]
    savings: SavingsEstimate
    flags: list[str]