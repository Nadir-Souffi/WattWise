from app.schemas.extraction import ExtractedBill

REQUIRED_FIELDS = ["year", "quarter", "old_index", "new_index", "kwh", "energy_amount_ht"]


def check_bill(bill: ExtractedBill) -> list[str]:
    """Return a list of human-readable warnings. An empty list means all checks passed."""
    warnings = []

    for field in REQUIRED_FIELDS:
        if getattr(bill, field) is None:
            warnings.append(f"Missing value: {field}")

    if bill.quarter is not None and not 1 <= bill.quarter <= 4:
        warnings.append("quarter must be between 1 and 4")

    if None not in (bill.old_index, bill.new_index, bill.kwh):
        if abs((bill.new_index - bill.old_index) - bill.kwh) > 0.5:
            warnings.append("new_index - old_index does not match kwh")

    if bill.tranches and bill.kwh is not None:
        if abs(sum(t.kwh for t in bill.tranches) - bill.kwh) > 0.5:
            warnings.append("tranche kWh do not add up to total kwh")

    if bill.tranches and bill.energy_amount_ht is not None:
        computed = sum(t.kwh * t.unit_price for t in bill.tranches)
        if abs(computed - bill.energy_amount_ht) > 1.0:
            warnings.append("tranche amounts do not add up to the electricity amount")

    return warnings