from pydantic import BaseModel

from app.schemas.analytics import BillAnalytics


class Insight(BaseModel):
    bill_id: int
    language: str
    explanation: str
    analytics: BillAnalytics