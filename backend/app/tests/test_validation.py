from app.schemas.extraction import ExtractedBill
from app.services.validation import check_bill

TRANCHES = [
    {"tranche_number": 1, "kwh": 125, "unit_price": 1.7787},
    {"tranche_number": 2, "kwh": 125, "unit_price": 4.1789},
    {"tranche_number": 3, "kwh": 629, "unit_price": 4.8120},
]

GOOD = {
    "invoice_number": None,
    "year": 2024,
    "quarter": 4,
    "invoice_date": "2024-12-05",
    "due_date": "2024-12-23",
    "old_index": 35338,
    "new_index": 36217,
    "kwh": 879,
    "energy_amount_ht": 3771.45,
    "total_payable": 4997.20,
    "tranches": TRANCHES,
}


def make_bill(**changes):
    return ExtractedBill(**{**GOOD, **changes})


def test_good_bill_has_no_warnings():
    assert check_bill(make_bill()) == []


def test_missing_kwh_is_flagged():
    warnings = check_bill(make_bill(kwh=None))
    assert "Missing value: kwh" in warnings


def test_index_mismatch_is_flagged():
    warnings = check_bill(make_bill(new_index=36300))
    assert any("new_index" in w for w in warnings)


def test_tranche_amount_mismatch_is_flagged():
    wrong = [dict(t) for t in TRANCHES]
    wrong[2]["unit_price"] = 9.0
    warnings = check_bill(make_bill(tranches=wrong))
    assert any("tranche amounts" in w for w in warnings)