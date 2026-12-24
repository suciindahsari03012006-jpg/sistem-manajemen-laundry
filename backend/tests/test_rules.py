from ai_evaluator.service import AIEvaluatorService
from ai_evaluator.mock_evaluator import MockAIEvaluator
from ai_evaluator.interface import IAIEvaluator
from schemas.contracts import GradingSummary
from pydantic import ValidationError
import pytest

from audit_log.tracker import MemoryLogTracker, LogEntry
from business_logic.solid import (
    ReportService,
    TextReport,
    DetailedReport,
    SummaryReport,
    CsvExporter,
    JsonExporter,
    ExportService
)
from retry_fallback.service import call_with_retry


# =========================
# 1. AUDIT LOG
# =========================

def test_audit_tracker_counts_and_unique_ips():
    tracker = MemoryLogTracker()

    tracker.record_log(LogEntry("127.0.0.1", "/health", 200))
    tracker.record_log(LogEntry("127.0.0.1", "/missing", 404))

    assert tracker.get_frequency_by_status()[200] == 1
    assert tracker.get_frequency_by_status()[404] == 1
    assert len(tracker.unique_ips) == 1


# =========================
# 2. DEPENDENCY INJECTION
# =========================

def test_dependency_injection_report():
    service = ReportService(TextReport())

    assert "1 data" in service.create([["contoh"]])


# =========================
# 3. RETRY DAN FALLBACK
# =========================

# Berhasil langsung tanpa retry
def test_retry_immediate_success():
    result = call_with_retry(
        "test_service",
        lambda: "berhasil",
        lambda: "fallback"
    )

    assert result["data"] == "berhasil"
    assert result["source"] == "primary"
    assert result["fallback"] is False


# Gagal sementara lalu berhasil
def test_retry_success():
    attempts = {"count": 0}

    def operation():
        attempts["count"] += 1

        if attempts["count"] < 3:
            raise TimeoutError("Simulasi timeout")

        return "berhasil"

    result = call_with_retry(
        "test_service",
        operation,
        lambda: "fallback"
    )

    assert result["data"] == "berhasil"
    assert result["source"] == "primary"
    assert result["fallback"] is False
    assert attempts["count"] == 3


# Gagal sampai seluruh retry habis
def test_retry_exhausted():
    attempts = {"count": 0}

    def operation():
        attempts["count"] += 1
        raise TimeoutError("Simulasi gagal")

    result = call_with_retry(
        "test_service",
        operation,
        lambda: "data cadangan"
    )

    assert attempts["count"] == 4
    assert result["fallback"] is True
    assert result["source"] == "fallback"


# Fallback berhasil digunakan
def test_retry_exhausted_uses_fallback():
    def operation():
        raise TimeoutError("Simulasi gagal")

    result = call_with_retry(
        "test_service",
        operation,
        lambda: "data cadangan"
    )

    assert result["data"] == "data cadangan"
    assert result["source"] == "fallback"
    assert result["fallback"] is True


# =========================
# 4. PENERAPAN SOLID
# =========================

# LSP: Dua implementasi dapat digunakan oleh pemanggil yang sama
def test_lsp_report_implementations():
    rows = [["Andi"], ["Budi"]]

    text_service = ReportService(TextReport())
    detailed_service = ReportService(DetailedReport())

    assert "2 data" in text_service.create(rows)
    assert "2" in detailed_service.create(rows)


# OCP: Menambahkan implementasi laporan baru
def test_ocp_can_add_new_report():
    service = ReportService(SummaryReport())

    result = service.create([["Andi"], ["Budi"]])

    assert result == {
        "total_data": 2,
        "status": "Laporan berhasil dibuat"
    }


# ISP: Dua interface ekspor digunakan sesuai kebutuhan
def test_isp_export_interfaces():
    rows = [["Andi", 2], ["Budi", 3]]

    csv_service = ExportService(CsvExporter())
    json_service = ExportService(JsonExporter())

    assert "Andi,2" in csv_service.export_data(rows)
    assert '"Andi"' in json_service.export_data(rows)


# =========================
# 5. AI EVALUATOR
# =========================

# Evaluasi berhasil
def test_ai_evaluator_success():
    service = AIEvaluatorService()

    result = service.evaluate({
        "customer_id": 1,
        "weight_kg": 2,
        "service_id": 1
    })

    assert result.grade == "A"
    assert result.similarity_score == 1


# Output sesuai skema Pydantic
def test_ai_evaluator_output_schema():
    evaluator = MockAIEvaluator()

    result = evaluator.evaluate({
        "customer_id": 1,
        "weight_kg": 2,
        "service_id": 1
    })

    assert isinstance(result, GradingSummary)
    assert result.grade in ["A", "B", "C", "D"]
    assert 0 <= result.similarity_score <= 1
    assert isinstance(result.notes, str)


# Output tidak valid ditolak Pydantic
def test_ai_evaluator_invalid_output():
    with pytest.raises(ValidationError):
        GradingSummary.model_validate({
            "grade": "E",
            "similarity_score": 1.5,
            "notes": "Data tidak valid"
        })


# Evaluator dapat diganti
def test_ai_evaluator_can_be_replaced():

    class AlternativeEvaluator(IAIEvaluator):
        def evaluate(self, payload: dict) -> GradingSummary:
            return GradingSummary(
                grade="B",
                similarity_score=0.8,
                notes="Evaluasi dari evaluator alternatif."
            )

    service = AIEvaluatorService(AlternativeEvaluator())

    result = service.evaluate({"customer_id": 1})

    assert result.grade == "B"
    assert result.similarity_score == 0.8
