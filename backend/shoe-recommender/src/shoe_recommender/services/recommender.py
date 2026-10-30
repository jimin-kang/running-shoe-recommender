from dataclasses import asdict
import json
from typing import List, Optional
from fastapi import Request
from shoe_recommender.database.models.shoe_stats import FeatureStats, ShoeFeatureStats

from sqlalchemy import select
from sqlalchemy.orm import Session

from shoe_recommender.database.models.shoe import Shoe
from shoe_recommender.schemas.preference import CategoricalTraitPreference, NumericTraitPreference, PreferenceRequest
from shoe_recommender.schemas.recommendation import (
    Recommendation,
    RecommendationResponse,
)
from shoe_recommender.schemas.shoe import ShoeResponse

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

    def __init__(self, shoe_stats: ShoeFeatureStats):
        """
        Our recomender needs shoe catalog statistics to compute shoe scores.

        Args:
            shoe_stats (ShoeFeatureStats): shoe catalog statistics
        """
        self.shoe_stats = shoe_stats # shoe stats required to normalize features

    def recommend(
        self,
        preferences: PreferenceRequest,
        db: Session,
        limit: Optional[int] = None,
    ) -> RecommendationResponse:
        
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
                if preference.equal_to:
                    conditions.append(column == preference.equal_to)
                else:
                    if preference.less_than:
                        conditions.append(column < preference.less_than)
                    if preference.greater_than:
                        conditions.append(column > preference.greater_than)    

        if conditions:
            statement = statement.where(*conditions)      
                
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
        Shoe score: similarity score equal to (1 - distance) 
        
        Distance = sum(w_i * P_i) / sum(w_i)
        * P_i = penalty for feature i
        * w_i = importance for feature i
        Note: similarity score normalizes by weight, so score will only be impacted by relative weight values instead of absolute values
        
        P_i computed by:
        - numeric features: z_i - p_i
            * z_i = standardized shoe value for feature i
            * p_i = standardized preference value for feature i 
        - categorical feature: 1 if (z_i != p_i) else 0
            * z_i = shoe value for feature i
            * p_i = preference value for feature i
        
        NOTE: this assumes one point difference for both numeric & categorical features are equivalent, not necessarily true
        Additionally, categorical features may be nominal & ordinal
        """
        # The score of a shoe will be inversely proportional to the distance between the user's shoe preferences & the shoe.
        # I.e. shoes closer to the user's preference vector will be scored higher (indicating a better match).
        
        # Compute weighted Manhattan distance between the shoe & quantitative attributes of user preferences.
        # Features are on z-scores to normalize the scale (i.e. 30g weight delta should not necessarily overpower a 3mm stack delta).        
        
        weights: List[float] = [] # list of feature importances
        numeric_distance = 0
        categorical_distance = 0
        recommendation_reasons: List[str] = []
        
        print(f"SCORING SHOE {shoe.model}...")
        shoe_dict = {c.name: getattr(shoe, c.name) for c in shoe.__table__.columns}
        print(f"{shoe_dict}")
        
        for trait_name, preference in preferences:
            shoe_trait_value = getattr(shoe, trait_name, None)
            
            print(f"Shoe trait: {trait_name} | Value: {shoe_trait_value}")
            
            # Only include shoe traits that the shoe has in the score
            if shoe_trait_value:    
                
                # Numeric features: compute weighted distance against the standardized shoe & preference values
                if isinstance(preference, NumericTraitPreference):
                    shoe_trait_stats: FeatureStats = getattr(self.shoe_stats, trait_name) 
                    z_score_pref = (preference.value - shoe_trait_stats.mean) / shoe_trait_stats.std 
                    z_score_trait = (shoe_trait_value - shoe_trait_stats.mean) / shoe_trait_stats.std
                    z_dist = abs(z_score_pref - z_score_trait)
                    
                    # add shoe trait to list of recommendation reasons if it's w/in certain standard deviation of user's preference
                    if z_dist < 0.75 and preference.importance > 0:
                        recommendation_reasons.append(f"{trait_name}: {shoe_trait_value}")
                    
                    weighted_dist = z_dist * preference.importance
                    numeric_distance += weighted_dist
                    weights.append(preference.importance)
                    print(f"\tNumeric score += {preference.importance} * {abs(z_score_pref - z_score_trait)}")
                    
                
                # Categorical traits: add to distance score if the preference value does not match the shoe value
                elif isinstance(preference, CategoricalTraitPreference):
                    preference_mismatch = (1 if preference.value != shoe_trait_value else 0)
                    weighted_dist = preference.importance * preference_mismatch
                    
                    # add shoe trait to list of recommendation reasons if it's w/in certain standard deviation of user's preference
                    if preference_mismatch == 0 and preference.importance > 0:
                        recommendation_reasons.append(f"{trait_name}: {shoe_trait_value}")
                    
                    categorical_distance += weighted_dist
                    weights.append(preference.importance)
                    print(f"\tCategorical score += {preference.importance} * {(1 if preference.value != shoe_trait_value else 0)}")
        
        print(f"NUMERIC DISTANCE: {numeric_distance}")
        print(f"CATEGORICAL DISTANCE: {categorical_distance}")
        print(f"WEIGHTS: {weights}")
        
        if sum(weights) == 0:
            similarity_score = 0
        else:
            normalized_distance_score = (numeric_distance + categorical_distance) / sum(weights)
            similarity_score = 1 - normalized_distance_score
            print(f"DISTANCE SCORE: {normalized_distance_score}")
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
            reasons=recommendation_reasons, 
        )
        
        
def get_recommender(request: Request) -> RecommendationService:
    """
    Dependency injector to yield the Recommendation Service.

    Args:
        request (Request): incoming request

    Returns:
        RecommendationService: application RecommendationService instance
    """
    return request.app.state.recommender