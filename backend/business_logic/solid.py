
from abc import ABC, abstractmethod
import json


# =================================
# 1. ISP - Interface Segregation
# =================================

class IReportGenerator(ABC):
    @abstractmethod
    def generate(self, rows):
        pass


class IDataExporter(ABC):
    @abstractmethod
    def export(self, rows):
        pass


# =================================
# 2. SRP - Single Responsibility
# =================================

class TextReport(IReportGenerator):
    def generate(self, rows):
        return f"Laporan berisi {len(rows)} data."


class DetailedReport(IReportGenerator):
    def generate(self, rows):
        return f"Total data laporan: {len(rows)}."


# =================================
# 3. OCP - Open Closed Principle
# =================================

class SummaryReport(IReportGenerator):
    # Implementasi baru tanpa mengubah ReportService.
    def generate(self, rows):
        return {
            "total_data": len(rows),
            "status": "Laporan berhasil dibuat"
        }


# =================================
# 4. IMPLEMENTASI EXPORTER
# =================================

class CsvExporter(IDataExporter):
    def export(self, rows):
        return "\n".join(
            ",".join(map(str, row))
            for row in rows
        )


class JsonExporter(IDataExporter):
    def export(self, rows):
        return json.dumps(rows, default=str)


# =================================
# 5. DIP - Dependency Inversion
# =================================

class ReportService:
    def __init__(self, generator: IReportGenerator):
        self.generator = generator

    def create(self, rows):
        return self.generator.generate(rows)


class ExportService:
    def __init__(self, exporter: IDataExporter):
        self.exporter = exporter

    def export_data(self, rows):
        return self.exporter.export(rows)
