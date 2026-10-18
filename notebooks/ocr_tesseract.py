import sys
from pathlib import Path

import pytesseract
from PIL import Image, ImageOps

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

image_path = Path(sys.argv[1])
original = Image.open(image_path)

variants = {
    "raw": original,
    "contrast": ImageOps.autocontrast(original.convert("L")),  # grayscale + stretch contrast
}

for variant_name, img in variants.items():
    for psm in (3, 4, 6, 11):
        text = pytesseract.image_to_string(img, lang="fra", config=f"--psm {psm}")
        out = image_path.with_suffix(f".{variant_name}.psm{psm}.txt")
        out.write_text(text, encoding="utf-8")
        print(f"{variant_name} / psm {psm}: {len(text)} characters -> {out.name}")