
from abc import ABC, abstractmethod
from schemas.contracts import GradingSummary


class IAIEvaluator(ABC):

    @abstractmethod
    def evaluate(self, payload: dict) -> GradingSummary:
        pass
