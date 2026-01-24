import logging
import os
import re
from .config import settings

PII_PATTERNS = [
    # phone numbers
    (re.compile(r"\b1[3-9]\d[-\s]?\d{4}[-\s]?\d{4}\b"), "[REDACTED_PHONE]"),
    # email addresses
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    # order numbers
    (re.compile(r"\bORD-\d{6,18}\b"), "[REDACTED_ORDER]"),
    (re.compile(r"\b\d{8,18}\b"), "[REDACTED_ID]"),
]

def redact(text: str) -> str:
    if not isinstance(text, str):
        return str(text)
    out = text
    for pat, rep in PII_PATTERNS:
        out = pat.sub(rep, out)
    return out

class RedactionFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if record.msg:
            record.msg = redact(str(record.msg))
        return True

def setup_logging():
    os.makedirs(os.path.dirname(settings.log_path), exist_ok=True)
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    fh = logging.FileHandler(settings.log_path, encoding="utf-8")
    fmt = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    fh.setFormatter(fmt)
    fh.addFilter(RedactionFilter())
    logger.addHandler(fh)