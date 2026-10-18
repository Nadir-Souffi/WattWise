import pandas as pd


def get_mock_bills() -> pd.DataFrame:
    """Return 12 months of fake bill data."""
    df = pd.DataFrame({
        "month": ["2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
                  "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"],
        "kwh": [310, 295, 280, 260, 300, 380, 450, 470, 360, 300, 320, 410],
    })
    df["amount"] = (df["kwh"] * 0.14 + 8).round(2)   # fake price: 0.14 per kWh + 8 fixed fee
    df["cost_per_kwh"] = df["amount"] / df["kwh"]
    return df