from collections import Counter, defaultdict, namedtuple
from abc import ABC, abstractmethod

LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])

class ILogTracker(ABC):
    @abstractmethod
    def record_log(self, entry: LogEntry): ...
    @abstractmethod
    def get_frequency_by_status(self): ...

class MemoryLogTracker(ILogTracker):
    def __init__(self):
        self.entries = []
        self.frequency = Counter({200: 0, 404: 0, 500: 0})
        self.endpoints_by_status = defaultdict(list)
        self.unique_ips = set()

    def record_log(self, entry: LogEntry):
        self.entries.append(entry)
        self.frequency[entry.status_code] += 1
        self.endpoints_by_status[entry.status_code].append(entry.endpoint)
        self.unique_ips.add(entry.ip_address)

    def get_frequency_by_status(self):
        return dict(self.frequency)

    def summary(self):
        return {
            "total_requests": len(self.entries),
            "frequency": self.get_frequency_by_status(),
            "endpoints_by_status": dict(self.endpoints_by_status),
            "unique_ip_count": len(self.unique_ips),
            "history": [e._asdict() for e in self.entries],
        }

tracker = MemoryLogTracker()
