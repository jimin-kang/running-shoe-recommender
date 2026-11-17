from typing import Any

from pydantic import BaseModel

from shoe_recommender.schemas.shoe import ShoeResponse


class TraitEvaluation(BaseModel):
    """Evaluation of a single shoe trait against the user's preference"""
    trait: str
    preferred_value: Any
    actual_value: Any
    penalty: float
    importance: float
    matched: bool | None

class Recommendation(BaseModel):
    """Model for a single shoe recommendation"""
    shoe: ShoeResponse
    score: float
    pros: list[str]
    cons: list[str]
    breakdown: list[TraitEvaluation]

class RecommendationResponse(BaseModel):
    recommendations: list[Recommendation]