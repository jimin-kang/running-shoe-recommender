import math

import pytest
from conftest import create_mock_shoe_db, reset_database
from shoe_recommender.database.models.shoe import (CushionLevel, Plate,
                                                   Responsiveness)
from shoe_recommender.schemas.preference import PreferenceRequest
from shoe_recommender.schemas.recommendation import TraitEvaluation
from shoe_recommender.services.recommender import RecommendationService


def test_recommender_filter_no_constraints(mock_db_session):
    """
    Test the Recommender doesn't filter any results if no constraints are specified.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # define shoe preferences w/ no constraints
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 250,
            "importance": 1,
            "constraint": False,
            "less_than": 230,
            "greater_than": 260,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 40,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate no shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    assert sorted(shoes, key=lambda shoe: shoe.model) == sorted(shoes_post_filter, key=lambda shoe: shoe.model)
    
def test_recommender_filter_numeric_constraints_specified_range(mock_db_session):
    """
    Test the Recommender filters numeric constraints correctly according to specified ranges.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # shoe preferences w/ constraints: 230g < weight < 260 AND heel_stack < 40mm
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 250,
            "importance": 1,
            "constraint": True,
            "less_than": 260,
            "greater_than": 230,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": True,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate the expected shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    
    expected_shoes = [shoe for shoe in shoes if (shoe.weight_g < 260 and shoe.weight_g > 230 and shoe.heel_stack_mm < 40)]
    assert sorted(expected_shoes, key=lambda shoe: shoe.model) == sorted(shoes_post_filter, key=lambda shoe: shoe.model)        


def test_recommender_filter_numeric_constraints_specified_range_overrides_equal_to(mock_db_session):
    """
    Test the Recommender prioritizes filtering on specified ranges over specific values 
    if both are supplied.
    
    I.e. if shoe preferences specify 230g < weight < 250g AND weight == 240g,
    the Recommender filtering should return all shoes that satisfy 230g < weight < 250g.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # shoe preferences w/ constraints: 230g < weight < 260g AND weight == 255g
    # filtered shoes should be all shoes within weight range (230g, 260g)
    DESIRED_WEIGHT = 255
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": DESIRED_WEIGHT,
            "importance": 1,
            "constraint": True,
            "less_than": 260,
            "greater_than": 230,
            "equal_to": DESIRED_WEIGHT
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate the expected shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    
    expected_shoes = [shoe for shoe in shoes if (shoe.weight_g < 260 and shoe.weight_g > 230)]
    assert sorted(expected_shoes, key=lambda shoe: shoe.model) == sorted(shoes_post_filter, key=lambda shoe: shoe.model)        


def test_recommender_filter_numeric_constraints_equal_to(mock_db_session):
    """
    Test the Recommender filters shoes correctly if exact values are specified for numeric constraints.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # shoe preferences w/ constraints: weight == 255g
    DESIRED_WEIGHT = 255
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": DESIRED_WEIGHT,
            "importance": 1,
            "constraint": True,
            "less_than": None,
            "greater_than": None,
            "equal_to": DESIRED_WEIGHT
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate the expected shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    
    expected_shoes = [shoe for shoe in shoes if (shoe.weight_g == DESIRED_WEIGHT)]
    assert sorted(expected_shoes, key=lambda shoe: shoe.model) == sorted(shoes_post_filter, key=lambda shoe: shoe.model)        


def test_recommender_filter_categorical_constraints(mock_db_session):
    """
    Test the Recommender filters shoes correctly based on categorical constraints.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # shoe preferences w/ constraints: HIGH responsiveness, CARBON plate
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 250,
            "importance": 1,
            "constraint": False,
            "less_than": 260,
            "greater_than": 230,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": True
        },
        "cushion": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "high",
            "importance": 1,
            "constraint": True
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate the expected shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    
    expected_shoes = [shoe for shoe in shoes if (shoe.responsiveness == Responsiveness.HIGH and shoe.plate == Plate.CARBON)]
    assert sorted(expected_shoes, key=lambda shoe: shoe.model) == sorted(shoes_post_filter, key=lambda shoe: shoe.model)        

    
def test_recommender_filter_numeric_and_categorical_constraints(mock_db_session):
    """
    Test the recommender filters shoes based on numeric & categorical constraints correctly.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # shoe preferences w/ constraints: HIGH cushion, 230g < weight < 260g
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 250,
            "importance": 1,
            "constraint": True,
            "less_than": 260,
            "greater_than": 230,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "high",
            "importance": 1,
            "constraint": True
        },
        "responsiveness": {
            "value": "high",
            "importance": 1,
            "constraint": False
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate the expected shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    
    expected_shoes = [shoe for shoe in shoes if (shoe.cushion == CushionLevel.HIGH and shoe.weight_g < 260 and shoe.weight_g > 230)]
    assert sorted(expected_shoes, key=lambda shoe: shoe.model) == sorted(shoes_post_filter, key=lambda shoe: shoe.model)        

    
def test_recommender_filter_impossible_constraints_returns_no_results(mock_db_session):
    """
    Test the Recommender filter returns no results if impossible constraints are specified.
    
    Ex: weight < 230g AND weight > 260g
    """
    reset_database(engine=mock_db_session.get_bind())
    _, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # shoe preferences w/ impossible constraints: 260g < weight < 230g
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 250,
            "importance": 1,
            "constraint": True,
            "less_than": 230,
            "greater_than": 260,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 30,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "high",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "high",
            "importance": 1,
            "constraint": False
        },
        "use_case": {
            "value": "daily",
            "importance": 1,
            "constraint": False
        }
    })
    
    # create recommender instance
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # validate the expected shoes are filtered
    shoes_post_filter = recommender._get_candidate_shoes(preferences=shoe_preferences, db=mock_db_session)
    assert shoes_post_filter == []        


def test_trait_match_strength_decreases_with_larger_penalty(mock_db_session):
    """
    Test the Recommender's computed match strength for a shoe trait decreases with a larger penalty.\n
    I.e. Trait match strength decreases as the shoe trait differs more from the user's preference.
    """
    reset_database(engine=mock_db_session.get_bind())
    _, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    weight_evaluation_a = TraitEvaluation(
        trait="weight",
        preferred_value=250,
        actual_value=240,
        penalty=1,
        importance=1,
        matched=None
    )
    weight_evaluation_b = TraitEvaluation(
        trait="weight",
        preferred_value=250,
        actual_value=230,
        penalty=2,
        importance=1,
        matched=None
    )
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    match_strength_a = recommender._compute_trait_match_strength(weight_evaluation_a)
    match_strength_b = recommender._compute_trait_match_strength(weight_evaluation_b)
    assert match_strength_a > match_strength_b
    
    
def test_trait_match_strength_decreases_with_larger_weight(mock_db_session):
    """
    Test that a shoe trait's match strength decreases if it's importance increases, holding the penalty the same.
    """
    reset_database(engine=mock_db_session.get_bind())
    _, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    weight_evaluation_a = TraitEvaluation(
        trait="weight",
        preferred_value=250,
        actual_value=240,
        penalty=1,
        importance=1,
        matched=None
    )
    weight_evaluation_b = TraitEvaluation(
        trait="weight",
        preferred_value=250,
        actual_value=240,
        penalty=1,
        importance=0.5,
        matched=None
    )
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    match_strength_a = recommender._compute_trait_match_strength(weight_evaluation_a)
    match_strength_b = recommender._compute_trait_match_strength(weight_evaluation_b)
    assert match_strength_a < match_strength_b
    
    
def test_score_shoe(mock_db_session):
    """
    Test that the Recommender scores shoes correctly & detects pros/cons.
    
    Shoes should be scored according to the following formula:\n
        Score = 1 / (1 + Distance) 
                
        Distance = sum(w_i * P_i) / sum(w_i)
        * P_i = penalty for feature i
        * w_i = importance for feature i
        
        P_i computed by:
        - numeric features: |z_i - p_i|
            * z_i = standardized shoe value for feature i
            * p_i = standardized preference value for feature i 
        - categorical feature: 1 if (z_i != p_i) else 0
            * z_i = shoe value for feature i
            * p_i = preference value for feature i
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # Score the Novablast 5 against sample preferences
    novablast_shoe = next((shoe for shoe in shoes if shoe.model == "Novablast 5"), None)
    if not novablast_shoe:
        pytest.fail("Shoe not found, can't test scoring.")
        
    # Preferences compared to the Novablast:
    # Similar in weight, forefoot/heel stack, responsiveness
    # Difference in plate (important), cushion (important), use case (less importance)
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 251,
            "importance": 1,
            "constraint": False,
            "less_than": 230,
            "greater_than": 260,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 35,
            "importance": 1,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 41,
            "importance": 1,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 1,
            "constraint": False
        },
        "cushion": {
            "value": "low",
            "importance": 1,
            "constraint": False
        },
        "responsiveness": {
            "value": "high",
            "importance": 0.67,
            "constraint": False
        },
        "use_case": {
            "value": "race",
            "importance": 0.5,
            "constraint": False
        }
    })
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    
    # Validate the score & the pros/cons
    novablast_recommendation = recommender._score_shoe(shoe=novablast_shoe, preferences=shoe_preferences)
    
    # expected score = 1 / (1 + distance)
    # distance = sum(w_i * P_i) / sum(w_i), where P_i = z_shoe - z_pref OR shoe.value != pref.value
    z_weight_pref = (shoe_preferences.weight_g.value - shoe_catalog_stats.weight_g.mean) / shoe_catalog_stats.weight_g.std
    z_weight_shoe = (novablast_shoe.weight_g - shoe_catalog_stats.weight_g.mean) / shoe_catalog_stats.weight_g.std
    weight_dist = abs(z_weight_pref - z_weight_shoe)
    
    z_heel_stack_pref = (shoe_preferences.heel_stack_mm.value - shoe_catalog_stats.heel_stack_mm.mean) / shoe_catalog_stats.heel_stack_mm.std
    z_heel_stack_shoe = (novablast_shoe.heel_stack_mm - shoe_catalog_stats.heel_stack_mm.mean) / shoe_catalog_stats.heel_stack_mm.std
    heel_stack_dist = abs(z_heel_stack_pref - z_heel_stack_shoe)
    
    z_forefoot_stack_pref = (shoe_preferences.forefoot_stack_mm.value - shoe_catalog_stats.forefoot_stack_mm.mean) / shoe_catalog_stats.forefoot_stack_mm.std
    z_forefoot_stack_shoe = (novablast_shoe.forefoot_stack_mm - shoe_catalog_stats.forefoot_stack_mm.mean) / shoe_catalog_stats.forefoot_stack_mm.std
    forefoot_stack_dist = abs(z_forefoot_stack_pref - z_forefoot_stack_shoe)
    
    plate_dist = 1 if novablast_shoe.plate != shoe_preferences.plate.value else 0
    cushion_dist = 1 if novablast_shoe.cushion != shoe_preferences.cushion.value else 0
    responsiveness_dist = 1 if novablast_shoe.responsiveness != shoe_preferences.responsiveness.value else 0
    use_case_dist = 1 if novablast_shoe.use_case != shoe_preferences.use_case.value else 0
    
    novablast_distance = (shoe_preferences.weight_g.importance * weight_dist \
        + shoe_preferences.heel_stack_mm.importance * heel_stack_dist \
        + shoe_preferences.forefoot_stack_mm.importance * forefoot_stack_dist \
        + shoe_preferences.plate.importance * plate_dist \
        + shoe_preferences.cushion.importance * cushion_dist \
        + shoe_preferences.responsiveness.importance * responsiveness_dist \
        + shoe_preferences.use_case.importance * use_case_dist) \
        / (shoe_preferences.weight_g.importance + shoe_preferences.heel_stack_mm.importance + shoe_preferences.forefoot_stack_mm.importance + shoe_preferences.plate.importance + shoe_preferences.cushion.importance + shoe_preferences.responsiveness.importance + shoe_preferences.use_case.importance)
    novablast_score_expected = 1 / (1 + novablast_distance)
    
    assert math.isclose(novablast_score_expected, novablast_recommendation.score, rel_tol=1e-3)
    
    # Pros: weight, forefoot/heel stack, responsiveness
    # Cons: plate, cushion
    assert len(novablast_recommendation.pros) == 4
    assert len(novablast_recommendation.cons) == 2
    
    
def test_score_shoe_with_zero_weights_returns_zero(mock_db_session):
    """
    Test the Recommender returns a shoe score of 0 if the user's preferences contain only zero weights.
    """
    reset_database(engine=mock_db_session.get_bind())
    shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
    
    # Score the Novablast 5 against sample preferences
    novablast_shoe = next((shoe for shoe in shoes if shoe.model == "Novablast 5"), None)
    if not novablast_shoe:
        pytest.fail("Shoe not found, can't test scoring.")
        
    # Preferences that specify all zero weights should score the shoe as 0
    shoe_preferences = PreferenceRequest.model_validate({
        "weight_g": {
            "value": 251,
            "importance": 0,
            "constraint": False,
            "less_than": 230,
            "greater_than": 260,
            "equal_to": None
        },
        "forefoot_stack_mm": {
            "value": 35,
            "importance": 0,
            "constraint": False,
            "less_than": None,
            "greater_than": None,
            "equal_to": None
        },
        "heel_stack_mm": {
            "value": 41,
            "importance": 0,
            "constraint": False,
            "less_than": 40,
            "greater_than": None,
            "equal_to": None
        },
        "plate": {
            "value": "carbon",
            "importance": 0,
            "constraint": False
        },
        "cushion": {
            "value": "low",
            "importance": 0,
            "constraint": False
        },
        "responsiveness": {
            "value": "high",
            "importance": 0,
            "constraint": False
        },
        "use_case": {
            "value": "race",
            "importance": 0,
            "constraint": False
        }
    })
    recommender = RecommendationService()
    recommender.initialize(shoe_stats=shoe_catalog_stats)
    novablast_recommendation = recommender._score_shoe(shoe=novablast_shoe, preferences=shoe_preferences)
    
    assert novablast_recommendation.score == 0
