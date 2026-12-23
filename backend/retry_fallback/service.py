
import json
import logging
import time

from datetime import datetime, timezone
from pathlib import Path


# =========================
# KONFIGURASI FILE LOG
# =========================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = PROJECT_ROOT / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "retry-fallback.jsonl"


# =========================
# KONFIGURASI LOGGER
# =========================

logger = logging.getLogger("retry_fallback")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    handler.setFormatter(
        logging.Formatter("%(message)s")
    )

    logger.addHandler(handler)


# =========================
# FUNGSI LOG TERSTRUKTUR
# =========================

def write_log(
    service_name,
    attempt,
    status,
    error=None,
    fallback_active=False
):
    log_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": service_name,
        "attempt": attempt,
        "status": status,
        "error": error,
        "fallback_active": fallback_active
    }

    logger.info(
        json.dumps(log_data, ensure_ascii=False)
    )


# =========================
# RETRY DAN FALLBACK
# =========================

def call_with_retry(
    service_name,
    operation,
    fallback,
    max_retries=3,
    base_delay=0.25
):
    if max_retries < 0:
        raise ValueError("max_retries tidak boleh negatif")

    if base_delay < 0:
        raise ValueError("base_delay tidak boleh negatif")

    # Percobaan pertama + maksimal 3 retry
    for attempt in range(max_retries + 1):

        try:
            result = operation()

            write_log(
                service_name=service_name,
                attempt=attempt + 1,
                status="success"
            )

            return {
                "data": result,
                "source": "primary",
                "fallback": False
            }

        except (TimeoutError, ConnectionError) as exc:

            write_log(
                service_name=service_name,
                attempt=attempt + 1,
                status="failed",
                error=str(exc)
            )

            # Exponential backoff
            if attempt < max_retries:
                delay = base_delay * (2 ** attempt)
                time.sleep(delay)

    # Semua percobaan utama gagal, jalankan fallback
    try:
        result = fallback()

        write_log(
            service_name=service_name,
            attempt=max_retries + 1,
            status="fallback_success",
            error="retry exhausted",
            fallback_active=True
        )

        return {
            "data": result,
            "source": "fallback",
            "fallback": True
        }

    except Exception as exc:

        write_log(
            service_name=service_name,
            attempt=max_retries + 1,
            status="fallback_failed",
            error=str(exc),
            fallback_active=True
        )

        raise
