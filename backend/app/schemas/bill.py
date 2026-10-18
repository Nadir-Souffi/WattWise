from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Tranche(BaseModel):
    """One pricing tranche: how many kWh were billed at which price."""
    model_config = ConfigDict(from_attributes=True)

    tranche_number: int = Field(ge=1, le=4)
    kwh: float = Field(ge=0)
    unit_price: float = Field(gt=0, description="Price per kWh before tax")


class BillCreate(BaseModel):
    """What the client sends when creating a bill."""
    invoice_number: str | None = None
    year: int = Field(ge=2000, le=2100)
    quarter: int = Field(ge=1, le=4)
    invoice_date: date | None = None
    due_date: date | None = None
    old_index: float = Field(ge=0)
    new_index: float = Field(ge=0)
    kwh: float = Field(gt=0)
    energy_amount_ht: float = Field(gt=0, description="Electricity amount before tax")
    total_payable: float = Field(gt=0, description="Whole bill, taxes included")
    tranches: list[Tranche] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_consistency(self):
        if abs((self.new_index - self.old_index) - self.kwh) > 0.5:
            raise ValueError("new_index - old_index must equal kwh")
        if self.tranches and abs(sum(t.kwh for t in self.tranches) - self.kwh) > 0.5:
            raise ValueError("tranche kWh must add up to total kwh")
        return self


class Bill(BillCreate):
    """What the API returns: the same fields plus ones the server adds."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    cost_per_kwh: float