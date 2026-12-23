
from schemas.contracts import GradingSummary
from ai_evaluator.interface import IAIEvaluator


class MockAIEvaluator(IAIEvaluator):

    def evaluate(self, payload: dict) -> GradingSummary:
        required = ["customer_id", "weight_kg", "service_id"]

        score = sum(
            1 for key in required if key in payload
        ) / len(required)

        grade = (
            "A" if score == 1
            else "C" if score >= 0.66
            else "D"
        )

        return GradingSummary(
            grade=grade,
            similarity_score=score,
            notes="Evaluasi simulasi kelengkapan data pesanan."
        )
