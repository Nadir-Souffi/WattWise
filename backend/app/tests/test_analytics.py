from app.schemas.bill import Bill
from app.services.analytics import (
    analyze_bill,
    compare_bills,
    estimate_savings,
    marginal_price,
    tranche_breakdown,
)
from app.tests.test_bills import VALID_BILL

BASE = {
    "id": 1,
    "year": 2024,
    "quarter": 4,
    "old_index": 35338,
    "new_index": 36217,
    "kwh": 879,
    "energy_amount_ht": 3771.45,
    "total_payable": 4997.20,
    "cost_per_kwh": 4.2906,
    "tranches": [
        {"tranche_number": 1, "kwh": 125, "unit_price": 1.7787},
        {"tranche_number": 2, "kwh": 125, "unit_price": 4.1789},
        {"tranche_number": 3, "kwh": 629, "unit_price": 4.8120},
    ],
}


def make_bill(**changes):
    return Bill(**{**BASE, **changes})


def test_tranche_breakdown_shares():
    breakdown = tranche_breakdown(make_bill())
    assert [t.tranche_number for t in breakdown] == [1, 2, 3]
    assert breakdown[2].share_of_cost == 80.3


def test_marginal_price_is_highest_used_tranche():
    assert marginal_price(make_bill()) == 4.812


def test_savings_within_top_tranche():
    estimate = estimate_savings(make_bill(), 100)
    assert estimate.saving_ht == 481.2
    assert estimate.new_cost_ht == 3290.25


def test_savings_crossing_into_lower_tranche():
    # 700 kWh: all 629 of tranche 3, then 71 from tranche 2
    estimate = estimate_savings(make_bill(), 700)
    assert estimate.saving_ht == 3323.45


def test_savings_capped_at_total_consumption():
    estimate = estimate_savings(make_bill(), 5000)
    assert estimate.reduce_kwh == 879
    assert estimate.new_cost_ht == 0.0


def test_compare_with_previous_quarter():
    previous = make_bill(
        id=2, quarter=3, old_index=100, new_index=800,
        kwh=700, energy_amount_ht=3000, tranches=[],
    )
    comparisons = compare_bills(make_bill(), [make_bill(), previous])
    assert len(comparisons) == 1
    assert "previous quarter" in comparisons[0].label
    assert comparisons[0].kwh_change_pct == 25.6


def test_no_comparisons_without_history():
    bill = make_bill()
    assert compare_bills(bill, [bill]) == []


def test_flags_expensive_tranche_and_rise():
    previous = make_bill(
        id=2, quarter=3, old_index=100, new_index=800,
        kwh=700, energy_amount_ht=3000, tranches=[],
    )
    result = analyze_bill(make_bill(), [make_bill(), previous])
    assert any("tranche 3" in f for f in result.flags)
    assert any("higher than" in f for f in result.flags)


def test_analytics_endpoint(client):
    client.post("/bills/", json=VALID_BILL)

    response = client.get("/analytics/1?reduce_kwh=100")

    assert response.status_code == 200
    data = response.json()
    assert data["marginal_price_per_kwh"] == 4.812
    assert data["savings"]["saving_ht"] == 481.2


def test_analytics_unknown_bill_is_404(client):
    assert client.get("/analytics/999").status_code == 404