import re
from typing import List


def extract_text_from_image(image_bytes: bytes) -> str:
    try:
        import pytesseract
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(img)
        return text
    except ImportError:
        raise RuntimeError("pytesseract or Pillow not installed")
    except Exception as e:
        raise RuntimeError(f"OCR failed: {e}")


def parse_ingredients_from_text(text: str) -> List[str]:
    words = re.split(r"[\n,;]+", text)
    cleaned = []
    for w in words:
        w = w.strip().lower()
        w = re.sub(r"[^a-z\s]", "", w).strip()
        if len(w) > 2:
            cleaned.append(w)
    return list(set(cleaned))
