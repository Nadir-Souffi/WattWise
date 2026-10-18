from app.schemas.extraction import ExtractedBill
from app.services.extraction import ExtractionError

FAKE_DRAFT = {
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
    "tranches": [
        {"tranche_number": 1, "kwh": 125, "unit_price": 1.7787},
        {"tranche_number": 2, "kwh": 125, "unit_price": 4.1789},
        {"tranche_number": 3, "kwh": 629, "unit_price": 4.8120},
    ],
}

FILES = {"file": ("bill.png", b"fake image bytes", "image/png")}


def fake_gemini(**changes):
    """Build a stand-in for extract_bill() that returns our fake draft."""
    def fake(image_bytes, mime_type):
        return ExtractedBill(**{**FAKE_DRAFT, **changes})
    return fake


def test_extract_returns_draft_without_warnings(client, monkeypatch):
    monkeypatch.setattr("app.api.extract.extract_bill", fake_gemini())

    response = client.post("/extract/", files=FILES)

    assert response.status_code == 200
    data = response.json()
    assert data["bill"]["kwh"] == 879
    assert data["warnings"] == []


def test_extract_flags_inconsistent_draft(client, monkeypatch):
    monkeypatch.setattr("app.api.extract.extract_bill", fake_gemini(new_index=36300))

    response = client.post("/extract/", files=FILES)

    assert response.status_code == 200
    assert any("new_index" in w for w in response.json()["warnings"])


def test_extract_reports_ai_failure_as_502(client, monkeypatch):
    def broken(image_bytes, mime_type):
        raise ExtractionError("The AI service is busy, please try again later")

    monkeypatch.setattr("app.api.extract.extract_bill", broken)

    response = client.post("/extract/", files=FILES)

    assert response.status_code == 502
    assert "busy" in response.json()["detail"]


def test_extract_rejects_wrong_file_type(client, monkeypatch):
    def must_not_be_called(image_bytes, mime_type):
        raise AssertionError("Gemini should not be called for a bad file")

    monkeypatch.setattr("app.api.extract.extract_bill", must_not_be_called)

    response = client.post("/extract/", files={"file": ("notes.txt", b"hello", "text/plain")})

    assert response.status_code == 415


def test_extract_rejects_large_file(client, monkeypatch):
    monkeypatch.setattr("app.api.extract.extract_bill", fake_gemini())
    monkeypatch.setattr("app.api.extract.MAX_FILE_SIZE", 10)

    response = client.post("/extract/", files={"file": ("big.png", b"x" * 11, "image/png")})

    assert response.status_code == 413