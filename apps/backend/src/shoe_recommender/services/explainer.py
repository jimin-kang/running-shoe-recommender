from pydantic import BaseModel

from shoe_recommender.database.models.shoe import (
    CushionLevel,
    Plate,
    Responsiveness,
    UseCase,
)
from shoe_recommender.schemas.recommendation import TraitEvaluation
from shoe_recommender.services.constants import (
    TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH,
    TRAIT_MATCH_STRENGTH_THRESHOLD_LOW,
)


class Explainer(BaseModel):
    """
    Class to generate reasons for why specific shoe traits would cause a user to like/dislike a shoe.
    """
    
    def __init__(self):
        ...
        
    def generate_reason(self, evaluation: TraitEvaluation, match_score: float) -> str:
        EXPLANATION_GENERATORS = {
            "weight_g": self.explain_weight,
            "heel_stack_mm": self.explain_heel_stack,
            "forefoot_stack_mm": self.explain_forefoot_stack,
            "plate": self.explain_plate,
            "responsiveness": self.explain_responsiveness,
            "cushion": self.explain_cushion,
            "use_case": self.explain_use_case,
            "terrain": self.explain_terrain
        }
        
        generator = EXPLANATION_GENERATORS.get(evaluation.trait)
        if generator is None:
            print(f"No generator found for '{evaluation.trait}'")
            return ""

        print(f"Generating explanation for '{evaluation.trait}'")
        return generator(evaluation, match_score)
        
    
    def explain_weight(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, float) and isinstance(evaluation.preferred_value, float)):
            raise RuntimeError(f"Attempt to explain weight for non-numeric trait: {evaluation.trait}")
        
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Weighs {evaluation.actual_value} g, "
                f"close to your preferred weight of "
                f"{evaluation.preferred_value} g."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Weighs {evaluation.actual_value} g, "
                f"is far from your preferred weight of "
                f"{evaluation.preferred_value} g."
            )
        else:
            return (
                f"Weighs {evaluation.actual_value} g, "
                f"which is neither close nor far from your "
                f"preferred shoe weight of {evaluation.preferred_value} g."
            )

    def explain_heel_stack(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, float) and isinstance(evaluation.preferred_value, float)):
            raise RuntimeError(f"Attempt to explain heel stack for non-numeric trait: {evaluation.trait}")
                
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Has a {evaluation.actual_value} mm heel stack, "
                f"close to your preferred heel stack of "
                f"{evaluation.preferred_value} mm."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Has a {evaluation.actual_value} mm heel stack, "
                f"which is far from your preferred heel stack of "
                f"{evaluation.preferred_value} mm."
            )
        else:
            return (
                f"Has a heel stack of {evaluation.actual_value} mm, "
                f"which differs from your "
                f"preferred heel stack of {evaluation.preferred_value} mm."
            )
            
    def explain_forefoot_stack(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, float) and isinstance(evaluation.preferred_value, float)):
            raise RuntimeError(f"Attempt to explain forefoot stack for non-numeric trait: {evaluation.trait}")
                
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Has a {evaluation.actual_value} mm forefoot stack, "
                f"close to your preferred forefoot stack of "
                f"{evaluation.preferred_value} mm."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Has a {evaluation.actual_value} mm forefoot stack, "
                f"which is far from your preferred forefoot stack of "
                f"{evaluation.preferred_value} mm."
            )
        else:
            return (
                f"Has a forefoot stack of {evaluation.actual_value} mm, "
                f"which differs from your "
                f"preferred forefoot stack of {evaluation.preferred_value} mm."
            )
            
    def explain_plate(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, Plate) and isinstance(evaluation.preferred_value, Plate)):
            raise RuntimeError(
                f"Attempt to explain plate for trait of incompatible type: "
                f"{evaluation.trait} has type {type(evaluation.actual_value).__name__}"
            )
                
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Features a {evaluation.actual_value.value} plate, "
                f"matching your preference for "
                f"{evaluation.preferred_value.value} plates."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Features a {evaluation.actual_value.value} plate, "
                f"which differs from your preference for "
                f"{evaluation.preferred_value.value} plates."
            )
        else: # NOTE: Currently all categorical attributes are nominal, so no notion of a "closer" match. May revisit if we convert this to nominal.
            return (
                f"Features a {evaluation.actual_value.value} plate, "
                f"which differs from your preferred choice of {evaluation.preferred_value.value} plate."
            )

    def explain_cushion(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, CushionLevel) and isinstance(evaluation.preferred_value, CushionLevel)):
            raise RuntimeError(
                f"Attempt to explain cushion level for trait of incompatible type: "
                f"{evaluation.trait} has type {type(evaluation.actual_value).__name__}"
            )
        
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Features {evaluation.actual_value.value} cushioning, "
                f"matching your preference for a "
                f"{evaluation.preferred_value.value} amount of cushion."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Features {evaluation.actual_value.value} cushioning, "
                f"which differs from your preference for a "
                f"{evaluation.preferred_value.value} amount of cushion."
            )
        else: # NOTE: May revisit if we convert this to nominal.
            return (
                f"Features {evaluation.actual_value.value} cushioning, "
                f"which differs from your preferred level of {evaluation.preferred_value.value} cushioning."
            )

    def explain_responsiveness(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, Responsiveness) and isinstance(evaluation.preferred_value, Responsiveness)):
            raise RuntimeError(
                f"Attempt to explain responsiveness for trait of incompatible type: "
                f"{evaluation.trait} has type {type(evaluation.actual_value).__name__}"
            )
        
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Features {evaluation.actual_value.value} responsiveness, "
                f"matching your preference for a "
                f"{evaluation.preferred_value.value} amount of responsiveness."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Features {evaluation.actual_value.value} responsiveness, "
                f"which differs from your preference for a "
                f"{evaluation.preferred_value.value} amount of responsiveness."
            )
        else: # NOTE: May revisit if we convert this to nominal.
            return (
                f"Features {evaluation.actual_value.value} responsiveness, "
                f"which differs from your preferred level of {evaluation.preferred_value.value} responsiveness."
            )
            
    def explain_use_case(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, UseCase) and isinstance(evaluation.preferred_value, UseCase)):
            raise RuntimeError(
                f"Attempt to explain use case for trait of incompatible type: "
                f"{evaluation.trait} has type {type(evaluation.actual_value).__name__}"
            )
            
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Ideal for {evaluation.actual_value.value} training, "
                f"matching your preference for "
                f"{evaluation.preferred_value.value} use."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Ideal for {evaluation.actual_value.value} training, "
                f"different from your preference for "
                f"{evaluation.preferred_value.value} use."
            )
        else: # NOTE: May revisit if we convert this to nominal.
            return (
                f"Ideal for {evaluation.actual_value.value} training, "
                f"which differs from your preferred mode of {evaluation.preferred_value.value} training."
            )
            
    def explain_terrain(self, evaluation: TraitEvaluation, match_score: float) -> str:
        if not (isinstance(evaluation.actual_value, str) and isinstance(evaluation.preferred_value, str)):
            raise RuntimeError(
                f"Attempt to explain terrain for trait of incompatible type: "
                f"{evaluation.trait} has type {type(evaluation.actual_value).__name__}"
            )
        
        if match_score >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
            return (
                f"Ideal for running on {evaluation.actual_value}, "
                f"matching your preference for "
                f"running on {evaluation.preferred_value}."
            )
        elif match_score <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
            return (
                f"Ideal for running on {evaluation.actual_value}, "
                f"different from your preference for "
                f"running on {evaluation.preferred_value}."
            )
        else: # NOTE: May revisit if we convert this to nominal.
            return (
                f"Ideal for running on {evaluation.actual_value}, "
                f"which differs from your preferred choice of {evaluation.preferred_value} running."
            )
