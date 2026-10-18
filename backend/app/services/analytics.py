from app.schemas.analytics import BillAnalytics, Comparison, SavingsEstimate, TrancheShare
from app.schemas.bill import Bill


def pct_change(new: float, old: float) -> float:
    if old == 0:
        return 0.0
    return round((new - old) / old * 100, 1)


def tranche_breakdown(bill: Bill) -> list[TrancheShare]:
    tranches = sorted(bill.tranches, key=lambda t: t.tranche_number)
    costs = [t.kwh * t.unit_price for t in tranches]
    total = sum(costs)
    return [
        TrancheShare(
            tranche_number=t.tranche_number,
            kwh=t.kwh,
            unit_price=t.unit_price,
            cost=round(cost, 2),
            share_of_cost=round(cost / total * 100, 1) if total else 0.0,
        )
        for t, cost in zip(tranches, costs)
    ]


def marginal_price(bill: Bill) -> float | None:
    """Price of the next kWh = unit price of the highest tranche already reached."""
    used = [t for t in bill.tranches if t.kwh > 0]
    if not used:
        return None
    return max(used, key=lambda t: t.tranche_number).unit_price


def estimate_savings(bill: Bill, reduce_kwh: float) -> SavingsEstimate:
    """Remove kWh starting from the most expensive tranche, moving down."""
    reduce_kwh = min(reduce_kwh, bill.kwh)
    remaining = reduce_kwh
    saving = 0.0
    for t in sorted(bill.tranches, key=lambda t: t.tranche_number, reverse=True):
        removed = min(remaining, t.kwh)
        saving += removed * t.unit_price
        remaining -= removed
    if not bill.tranches:                      # no tranche data: use the average price
        saving = reduce_kwh * bill.cost_per_kwh
    return SavingsEstimate(
        reduce_kwh=reduce_kwh,
        saving_ht=round(saving, 2),
        new_cost_ht=round(bill.energy_amount_ht - saving, 2),
    )


def previous_quarter(year: int, quarter: int) -> tuple[int, int]:
    return (year, quarter - 1) if quarter > 1 else (year - 1, 4)


def compare_bills(bill: Bill, all_bills: list[Bill]) -> list[Comparison]:
    by_period = {(b.year, b.quarter): b for b in all_bills}
    candidates = [
        (previous_quarter(bill.year, bill.quarter), "previous quarter"),
        ((bill.year - 1, bill.quarter), "same quarter last year"),
    ]
    results = []
    for (year, quarter), name in candidates:
        other = by_period.get((year, quarter))
        if other is not None:
            results.append(
                Comparison(
                    label=f"{name} (Q{quarter} {year})",
                    kwh_change_pct=pct_change(bill.kwh, other.kwh),
                    cost_change_pct=pct_change(bill.energy_amount_ht, other.energy_amount_ht),
                )
            )
    return results


def build_flags(comparisons: list[Comparison], breakdown: list[TrancheShare]) -> list[str]:
    flags = []
    for c in comparisons:
        if c.kwh_change_pct >= 25:
            flags.append(f"Consumption is {c.kwh_change_pct}% higher than {c.label}.")
    if breakdown:
        top = max(breakdown, key=lambda t: t.share_of_cost)
        if top.tranche_number >= 3 and top.share_of_cost >= 50:
            flags.append(
                f"{top.share_of_cost}% of your electricity cost comes from "
                f"tranche {top.tranche_number}, an expensive tranche."
            )
    return flags


def analyze_bill(bill: Bill, all_bills: list[Bill], reduce_kwh: float = 100.0) -> BillAnalytics:
    breakdown = tranche_breakdown(bill)
    comparisons = compare_bills(bill, all_bills)
    return BillAnalytics(
        bill_id=bill.id,
        average_price_per_kwh=bill.cost_per_kwh,
        marginal_price_per_kwh=marginal_price(bill),
        tranches=breakdown,
        comparisons=comparisons,
        savings=estimate_savings(bill, reduce_kwh),
        flags=build_flags(comparisons, breakdown),
    )