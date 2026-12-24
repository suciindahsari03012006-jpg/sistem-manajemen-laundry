
from collections import Counter, defaultdict, namedtuple
from abc import ABC, abstractmethod

# 1. Immutable data structure
LogEntry = namedtuple(
    "LogEntry",
    ["ip_address", "endpoint", "status_code"]
)


# 2. Interface audit log
class ILogTracker(ABC):

    @abstractmethod
    def record_log(self, entry: LogEntry):
        pass

    @abstractmethod
    def get_frequency_by_status(self):
        pass


# 3. Implementasi MemoryLogTracker
class MemoryLogTracker(ILogTracker):

    def __init__(self):
        self.entries = []
        self.frequency = Counter({200: 0, 404: 0, 500: 0})
        self.endpoints_by_status = defaultdict(list)
        self.unique_ips = set()

    # 4. Mencatat aktivitas
    def record_log(self, entry: LogEntry):

        if not isinstance(entry.status_code, int) or isinstance(entry.status_code, bool):
            raise TypeError("status_code harus berupa integer")

        self.entries.append(entry)
        self.frequency[entry.status_code] += 1
        self.endpoints_by_status[entry.status_code].append(entry.endpoint)
        self.unique_ips.add(entry.ip_address)

    # 5. Menghitung frekuensi status
    def get_frequency_by_status(self):
        return dict(self.frequency)

    # 6. Menampilkan ringkasan audit log
    def summary(self):
        return {
            "total_requests": len(self.entries),
            "frequency": self.get_frequency_by_status(),
            "endpoints_by_status": dict(self.endpoints_by_status),
            "unique_ip_count": len(self.unique_ips),
            "history": [entry._asdict() for entry in self.entries],
        }


# 7. Membuat objek tracker
tracker = MemoryLogTracker()
