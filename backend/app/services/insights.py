import json
import hashlib
from typing import Literal

from app.schemas.analytics import BillAnalytics
from app.schemas.bill import Bill
from app.services.llm import generate_text

Language = Literal["en", "fr", "ar"]

LANGUAGE_NAMES = {"en": "English", "fr": "French", "ar": "Arabic"}

SYSTEM_PROMPT = """You explain household electricity bills to ordinary consumers in Algeria.
Amounts are in Algerian dinars (DA).
Rules:
- Use ONLY the figures in the JSON provided. Never calculate, estimate or invent numbers, and never add numbers of your own.
- Electricity uses tiered pricing: the price per kWh rises as consumption rises (tranches). Explain this simply.
- Be friendly, concrete and brief: about 150 words, plain text, no headings or bullet symbols.
- Structure: (1) what the bill shows, (2) why it costs what it does, (3) one or two practical suggestions based on the figures.
- Savings figures are before tax; say so.
- Do not give technical or legal advice beyond the figures."""


def bill_facts(bill: Bill, analytics: BillAnalytics) -> dict:
    return {
        "period": f"Q{bill.quarter} {bill.year}",
        "consumption_kwh": bill.kwh,
        "electricity_amount_before_tax": bill.energy_amount_ht,
        "analytics": analytics.model_dump(),
    }


def build_prompt(bill: Bill, analytics: BillAnalytics, language: Language) -> str:
    return (
        f"Write the explanation in {LANGUAGE_NAMES[language]}.\n\n"
        f"Bill data:\n{json.dumps(bill_facts(bill, analytics), ensure_ascii=False)}"
    )

def insight_key(bill: Bill, analytics: BillAnalytics, language: Language) -> str:
    raw = SYSTEM_PROMPT + build_prompt(bill, analytics, language)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
def explain_bill(bill: Bill, analytics: BillAnalytics, language: Language = "en") -> str:
    return generate_text(build_prompt(bill, analytics, language), SYSTEM_PROMPT)