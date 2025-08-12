# scripts/invoice_extractor_base.py

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional

from PyPDF2 import PdfReader, errors as pypdf_errors
import fitz  # PyMuPDF



CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "config.json"

DEFAULT_CONFIG = {
    "data_dir": "data",
    "output_dir": "output",
    "log_dir": "logs",
    "regex_patterns": {
        "invoice_number": r"(?:Invoice\s*#|Invoice\s*No\.?|Invoice\s*Number)\s*[:]?\s*([A-Za-z0-9\-]+)",
        "date": r"\b(\d{2}/\d{2}/\d{4})\b",
        "total_amount": r"(?:Total\s*[:]?\s*|Amount\s*Due\s*[:]?\s*)[^\d]*([\d,]+\.\d{2})"
    },
    "strict_validation": True,
    "require_fields": ["invoice_number", "total_amount"],
    "treat_fallback_as_error": True
}


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        print(f"[INFO] Created default config at {CONFIG_PATH}")
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    # fill any missing keys
    for k, v in DEFAULT_CONFIG.items():
        if k not in cfg:
            cfg[k] = v
    return cfg


def ensure_directories(cfg: dict) -> None:
    Path(cfg["data_dir"]).mkdir(parents=True, exist_ok=True)
    Path(cfg["output_dir"]).mkdir(parents=True, exist_ok=True)
    Path(cfg["log_dir"]).mkdir(parents=True, exist_ok=True)


def log_error(log_dir: Path, filename: str, message: str) -> None:
    log_file = log_dir / "error_log.txt"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat(timespec='seconds')}] {filename} | {message}\n")


def extract_text_from_pdf(pdf_path: Path) -> Tuple[Optional[str], Optional[str]]:
    """Return (text, source) where source in {'pypdf2','pymupdf'}, or (None, None) on failure."""
    # Attempt 1: PyPDF2
    first_err = None
    try:
        reader = PdfReader(str(pdf_path))
        text = "".join((p.extract_text() or "") for p in reader.pages)
        if text.strip():
            return text, "pypdf2"
    except (pypdf_errors.PdfReadError, Exception) as e:
        first_err = e

    # Attempt 2: PyMuPDF
    try:
        with fitz.open(str(pdf_path)) as doc:
            text = "".join(page.get_text() for page in doc)
        if text.strip():
            return text, "pymupdf"
    except Exception as e2:
        return None, None  # caller will log with context if needed

    # both produced empty text
    return None, None


def parse_invoice_data(text: str, patterns: dict) -> dict:
    inv = re.search(patterns["invoice_number"], text, re.IGNORECASE)
    dt = re.search(patterns["date"], text)
    tot = re.search(patterns["total_amount"], text, re.IGNORECASE)
    return {
        "invoice_number": inv.group(1) if inv else None,
        "date": dt.group(1) if dt else None,
        "total_amount": tot.group(1) if tot else None,
    }


def is_valid(parsed: dict, text: str, required: list[str]) -> bool:
    for key in required:
        if not parsed.get(key):
            return False
    low = text.lower()
    if ("invoice" not in low) or ("total" not in low):
        return False
    return True

def process_pdfs(file_to_process: Optional[str] = None) -> None:
    cfg = load_config()
    ensure_directories(cfg)

    DATA_DIR = Path(cfg["data_dir"])
    OUTPUT_DIR = Path(cfg["output_dir"])
    LOG_DIR = Path(cfg["log_dir"])
    patterns = cfg.get("regex_patterns", DEFAULT_CONFIG["regex_patterns"])
    strict = cfg.get("strict_validation", False)
    required = cfg.get("require_fields", ["invoice_number", "total_amount"])
    treat_fallback_as_error = cfg.get("treat_fallback_as_error", False)

    pdfs = [DATA_DIR / file_to_process] if file_to_process else list(DATA_DIR.glob("*.pdf"))
    if not pdfs:
        print(f"[INFO] No PDF files found in '{DATA_DIR}'.")
        return

    for pdf in pdfs:
        print(f"[INFO] Processing: {pdf.name}")

        text, source = extract_text_from_pdf(pdf)
        if text is None:
            print(f"❌ Skipped (unreadable): {pdf.name}")
            log_error(LOG_DIR, pdf.name, "Unreadable PDF (both extractors failed or empty text)")
            continue

        if source == "pymupdf" and treat_fallback_as_error:
            print(f"❌ Skipped (fallback only): {pdf.name}")
            log_error(LOG_DIR, pdf.name, "Readable only via fallback engine (treat_fallback_as_error)")
            continue

        parsed = parse_invoice_data(text, patterns)

        if strict and not is_valid(parsed, text, required):
            print(f"❌ Strict validation failed: {pdf.name}")
            log_error(LOG_DIR, pdf.name, f"Strict validation failed; parsed={parsed}")
            continue

        output = {
            "file_name": pdf.name,
            "parsed_fields": parsed,
            "engine": source,  # pypdf2 or pymupdf
            "raw_text": text
        }
        out_path = OUTPUT_DIR / f"{pdf.stem}.json"
        try:
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=4, ensure_ascii=False)
            print(f"✅ Saved: {out_path}")
        except Exception as e:
            print(f"❌ Write error (logged): {pdf.name}")
            log_error(LOG_DIR, pdf.name, f"Failed to write JSON: {e}")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    process_pdfs(arg)