VALID_BILL = {
    "year": 2024,
    "quarter": 4,
    "invoice_date": "2024-12-05",
    "due_date": "2024-12-23",
    "old_index": 35338,
    "new_index": 36217,
    "kwh": 879,
    "energy_amount_ht": 3771.45,
    "total_payable": 5047.20,
    "tranches": [
        {"tranche_number": 1, "kwh": 125, "unit_price": 1.7787},
        {"tranche_number": 2, "kwh": 125, "unit_price": 4.1789},
        {"tranche_number": 3, "kwh": 629, "unit_price": 4.8120},
    ],
}


def test_create_bill(client):
    response = client.post("/bills/", json=VALID_BILL)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["cost_per_kwh"] == 4.2906
    assert len(data["tranches"]) == 3


def test_get_bill_returns_tranches(client):
    client.post("/bills/", json=VALID_BILL)
    response = client.get("/bills/1")
    assert response.status_code == 200
    assert response.json()["tranches"][2]["kwh"] == 629


def test_list_bills_empty(client):
    response = client.get("/bills/")
    assert response.status_code == 200
    assert response.json() == []


def test_get_bill_not_found(client):
    assert client.get("/bills/999").status_code == 404


def test_inconsistent_index_rejected(client):
    bad_bill = {**VALID_BILL, "kwh": 900}
    assert client.post("/bills/", json=bad_bill).status_code == 422


def test_invalid_quarter_rejected(client):
    bad_bill = {**VALID_BILL, "quarter": 5}
    assert client.post("/bills/", json=bad_bill).status_code == 422