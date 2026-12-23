
from ai_evaluator.interface import IAIEvaluator
from ai_evaluator.mock_evaluator import MockAIEvaluator
from schemas.contracts import GradingSummary


class AIEvaluatorService:
    def __init__(self, evaluator: IAIEvaluator = None):
        self.evaluator = evaluator or MockAIEvaluator()

    def evaluate(self, payload: dict) -> GradingSummary:
        result = self.evaluator.evaluate(payload)
        return GradingSummary.model_validate(result)
