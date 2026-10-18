import sys
from pathlib import Path

from app.services.extraction import extract_bill
from app.services.validation import check_bill

path = Path(sys.argv[1])
bill = extract_bill(path.read_bytes(), "image/png")   # fine for a quick test with a PNG
print(bill.model_dump_json(indent=2))
print("Warnings:", check_bill(bill))