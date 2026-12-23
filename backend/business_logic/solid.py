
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
    # Bertugas membuat laporan berbentuk teks.
    def generate(self, rows):
        return f"Laporan berisi {len(rows)} data."


class DetailedReport(IReportGenerator):
    # Bertugas membuat laporan yang lebih terperinci.
    def generate(self, rows):
        return f"Total data laporan: {len(rows)}."


class CsvExporter(IDataExporter):
    # Bertugas mengekspor data ke format CSV.
    def export(self, rows):
        return "\n".join(
            ",".join(map(str, row))
            for row in rows
        )


class JsonExporter(IDataExporter):
    # Bertugas mengekspor data ke format JSON.
    def export(self, rows):
        return json.dumps(rows, default=str)


# =================================
# 3. OCP - Open Closed Principle
# =================================
# Jenis laporan baru bisa ditambahkan
# tanpa mengubah ReportService.


# =================================
# 4. LSP - Liskov Substitution
# =================================
# TextReport dan DetailedReport
# bisa saling menggantikan karena
# menggunakan interface yang sama.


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
