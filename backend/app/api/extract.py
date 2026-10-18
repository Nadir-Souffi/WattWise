from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import ALLOWED_TYPES, MAX_FILE_SIZE
from app.schemas.extraction import ExtractionResult
from app.services.extraction import ExtractionError, extract_bill
from app.services.validation import check_bill

router = APIRouter(prefix="/extract", tags=["extract"])


@router.post("/", response_model=ExtractionResult)
def extract_from_bill(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Only JPEG, PNG or PDF files are accepted")

    content = file.file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large (max 10 MB)")

    try:
        bill = extract_bill(content, file.content_type)
    except ExtractionError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    return ExtractionResult(bill=bill, warnings=check_bill(bill))