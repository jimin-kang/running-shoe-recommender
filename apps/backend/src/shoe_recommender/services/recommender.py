import json

from fastapi import Request
from shoe_recommender.schemas.exception import RecommenderNotInitialized
from sqlalchemy import select
from sqlalchemy.orm import Session

from shoe_recommender.database.models.shoe import Shoe
from shoe_recommender.database.models.shoe_stats import FeatureStats, ShoeFeatureStats
from shoe_recommender.schemas.preference import (
    CategoricalTraitPreference,
    NumericTraitPreference,
    PreferenceRequest,
)
from shoe_recommender.schemas.recommendation import (
    Recommendation,
    RecommendationResponse,
    TraitEvaluation,
)
from shoe_recommender.schemas.shoe import ShoeResponse
from shoe_recommender.services.constants import (
    TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH,
    TRAIT_MATCH_STRENGTH_THRESHOLD_LOW,
)
from shoe_recommender.services.explainer import Explainer

# Map preference field name to corresponding Shoe column
PREFERENCE_TO_SHOE_TRAIT = {
    "plate": Shoe.plate,
    "cushion": Shoe.cushion,
    "responsiveness": Shoe.responsiveness,
    "use_case": Shoe.use_case,
    "weight_g": Shoe.weight_g,
    "forefoot_stack_mm": Shoe.forefoot_stack_mm,
    "heel_stack_mm": Shoe.heel_stack_mm
}

class RecommendationService:
    """
    Service that generates shoe recommendations.
    """
    def __init__(self):
        # Shoe stats required to normalize features
        # Conditionally loaded upon a successful DB connection
        self._shoe_stats: ShoeFeatureStats | None = None

    def initialize(self, shoe_stats: ShoeFeatureStats) -> None:
        self._shoe_stats = shoe_stats
        self.explainer = Explainer()

    
    def recommend(
        self,
        preferences: PreferenceRequest,
        db: Session,
        limit: int | None = None,
    ) -> RecommendationResponse:
        if self._shoe_stats is None:
            raise RecommenderNotInitialized(
                "Recommendation service has not been initialized."
            )
    
        print(f"PREFERENCE REQUEST:\n{json.dumps(preferences.model_dump(mode='json'), indent=2)}")
        
        # filter shoes by hard constraints
        shoes = self._get_candidate_shoes(preferences=preferences, db=db)

        # rank the eligible shoes
        recommendations = [
            self._score_shoe(shoe, preferences)
            for shoe in shoes
        ]

        # return them (highest score first)
        recommendations.sort(
            key=lambda recommendation: recommendation.score,
            reverse=True,
        )
        return RecommendationResponse(
            recommendations=recommendations[:limit] if limit else recommendations
        )
        

    def _get_candidate_shoes(
        self,
        preferences: PreferenceRequest,
        db: Session
    ) -> list[Shoe]:
        """
        Filter out shoes based on user specified constraints.
        
        I.e. weight < 10 oz, 30 mm < stack < 40 mm, etc.  

        Args:
            preferences (PreferenceRequest): _description_
            db (Session): _description_

        Returns:
            list[Shoe]: _description_
        """
        statement = select(Shoe)
        conditions = []

        for trait_name, preference in preferences:
            # fetch column to filter on
            column = PREFERENCE_TO_SHOE_TRAIT.get(trait_name)
            if column is None:
                raise ValueError(
                    f"Unsupported constraint trait: {trait_name}"
                )
            
            # filter on categorical attribute
            if isinstance(preference, CategoricalTraitPreference) and preference.constraint:
                conditions.append(column == preference.value)
            
            # filter on numeric attribute
            if isinstance(preference, NumericTraitPreference) and preference.constraint:
                print(f"'{trait_name}' Preference:\n{preference.model_dump(mode='json')}")
                # If range of values is specified, filter on the range.
                # Otherwise, filter on the exact value
                if preference.less_than or preference.greater_than:
                    if preference.less_than:
                        print(f"\tAdding {column} < {preference.less_than} to query")
                        conditions.append(column < preference.less_than)
                    if preference.greater_than:
                        print(f"\tAdding {column} > {preference.greater_than} to query")
                        conditions.append(column > preference.greater_than)    
                elif preference.equal_to:
                    print(f"\tAdding {column} == {preference.equal_to} to query")
                    conditions.append(column == preference.equal_to)

        if conditions:
            statement = statement.where(*conditions)
        print(f"[_get_candidate_shoes]: {statement}")      
                
        return list(db.scalars(statement).all())


    def _score_shoe(
        self,
        shoe: Shoe,
        preferences: PreferenceRequest,
    ) -> Recommendation:
        """
        Generate a score for the shoe based on the User's preference.
        
        The shoe's score will be between 0 & 1, where higher scores indicate a better match for the user.

        Args:
            shoe (Shoe): shoe to score
            preferences (PreferenceRequest): user's shoe preferences

        Returns:
            Recommendation: the recommendation object containing the shoe score
        """
        
        """
        Shoe score (similarity) = 1 / (1 + distance) 
        
        Distance = sum(w_i * P_i) / sum(w_i)
        * P_i = penalty for feature i
        * w_i = importance for feature i
        Note: similarity score normalizes by weight, so score will only be impacted by relative weight values instead of absolute values
        
        P_i computed by:
        - numeric features: |z_i - p_i|
            * z_i = standardized shoe value for feature i
            * p_i = standardized preference value for feature i 
        - categorical feature: 1 if (z_i != p_i) else 0
            * z_i = shoe value for feature i
            * p_i = preference value for feature i
        
        NOTE: this assumes one point difference for both numeric & categorical features are equivalent, not necessarily true
        Additionally, categorical features may be nominal & ordinal
        """
        shoe_evaluations: list[TraitEvaluation] = []
        shoe_pros: list[str] = []
        shoe_cons: list[str] = []
        
        print(f"SCORING SHOE {shoe.model}...")
        shoe_dict = {c.name: getattr(shoe, c.name) for c in shoe.__table__.columns}
        print(f"{shoe_dict}")
        
        for trait_name, preference in preferences:
            shoe_trait_value = getattr(shoe, trait_name, None)
            
            print(f"Shoe trait: {trait_name} | Value: {shoe_trait_value}")
            
            # Only include shoe traits that the shoe has in the score
            # E.g. if a shoe doesn't have a heel stack recorded, don't score it
            if shoe_trait_value:   
                
                # Numeric features: compute weighted distance against the standardized shoe & preference values
                if isinstance(preference, NumericTraitPreference):
                    shoe_trait_stats: FeatureStats = getattr(self._shoe_stats, trait_name) 
                    z_score_pref = (preference.value - shoe_trait_stats.mean) / shoe_trait_stats.std 
                    z_score_shoe = (shoe_trait_value - shoe_trait_stats.mean) / shoe_trait_stats.std
                    z_dist = abs(z_score_pref - z_score_shoe)
                    
                    trait_evaluation = TraitEvaluation(
                        trait=trait_name,
                        preferred_value=preference.value,
                        actual_value=shoe_trait_value,
                        penalty=z_dist,
                        importance=preference.importance,
                        matched=None
                    )
                    shoe_evaluations.append(trait_evaluation)
                    shoe_trait_match_strength = self._compute_trait_match_strength(trait_evaluation)
                    print(f"Trait: {trait_evaluation.trait} | Value: {trait_evaluation.actual_value} | Preference: {trait_evaluation.preferred_value} | Match Score: {shoe_trait_match_strength}")
                    if shoe_trait_match_strength >= TRAIT_MATCH_STRENGTH_THRESHOLD_HIGH:
                        print(f"\tAdding {trait_evaluation.trait} to pros")
                        shoe_pros.append(self.explainer.generate_reason(trait_evaluation, shoe_trait_match_strength))
                    elif shoe_trait_match_strength <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
                        print(f"\tAdding {trait_evaluation.trait} to cons")
                        shoe_cons.append(self.explainer.generate_reason(trait_evaluation, shoe_trait_match_strength))            
                
                # Categorical traits: add to distance score if the preference value does not match the shoe value
                elif isinstance(preference, CategoricalTraitPreference):
                    trait_evaluation = TraitEvaluation(
                        trait=trait_name,
                        preferred_value=preference.value,
                        actual_value=shoe_trait_value,
                        penalty=(1 if preference.value != shoe_trait_value else 0),
                        importance=preference.importance,
                        matched=(False if preference.value != shoe_trait_value else True)
                    )
                    shoe_evaluations.append(trait_evaluation)
                    
                    shoe_trait_match_strength = self._compute_trait_match_strength(trait_evaluation)
                    print(f"Trait: {trait_evaluation.trait} | Value: {trait_evaluation.actual_value} | Preference: {trait_evaluation.preferred_value} | Match Score: {shoe_trait_match_strength}")
                    if trait_evaluation.matched: # only add categorical trait to list of pros if it matches the preference
                        print(f"\tAdding {trait_evaluation.trait} to pros")
                        shoe_pros.append(self.explainer.generate_reason(trait_evaluation, shoe_trait_match_strength))
                    elif shoe_trait_match_strength <= TRAIT_MATCH_STRENGTH_THRESHOLD_LOW:
                        print(f"\tAdding {trait_evaluation.trait} to cons")
                        shoe_cons.append(self.explainer.generate_reason(trait_evaluation, shoe_trait_match_strength))
                    
                    
        # if only zero weights were specified, return similarity score of 0
        if sum(e.importance for e in shoe_evaluations) == 0:
            similarity_score = 0
        else:
            distance_score = sum(e.importance * e.penalty for e in shoe_evaluations) / sum(e.importance for e in shoe_evaluations)
            similarity_score = 1 / (1 + distance_score)
            print(f"DISTANCE SCORE: {distance_score}")
            print(f"SIMILARITY SCORE: {similarity_score}")
            
        return Recommendation(
            shoe=ShoeResponse(
                id=shoe.id,
                brand=shoe.brand.name,
                model=shoe.model,
                weight_g=shoe.weight_g,
                heel_stack_mm=shoe.heel_stack_mm,
                forefoot_stack_mm=shoe.forefoot_stack_mm,
                drop_mm=shoe.drop_mm,
                use_case=shoe.use_case,
                terrain=shoe.terrain,
                plate=shoe.plate,
                cushion=shoe.cushion,
                responsiveness=shoe.responsiveness
            ),
            score=similarity_score,
            pros=shoe_pros,
            cons=shoe_cons,
            breakdown=shoe_evaluations 
        )
        
    def _compute_trait_match_strength(self, trait_evaluation: TraitEvaluation) -> float:
        """
        Compute how strong of a match the shoe trait is with the user's preference for that trait.
        
        A shoe trait is a good match to the user's preference if:
        - it's close to the user's preferred value
        - the user views the trait as important
        
        Bounded between 0 & 1, where 1 indicates a stronger match.
        """
        return 1 / (1 + trait_evaluation.importance * trait_evaluation.penalty) # trait_evaluation.importance * (1 - trait_evaluation.penalty)
    
        
def get_recommender(request: Request) -> RecommendationService:
    """
    Dependency injector to yield the Recommendation Service.

    Args:
        request (Request): incoming request

    Returns:
        RecommendationService: application RecommendationService instance
    """
    return request.app.state.recommender