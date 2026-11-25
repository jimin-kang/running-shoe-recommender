import pytest


def test_get_all_shoes(client):
    """
    Test API for fetching all shoes returns all shoes.
    """
    response = client.get("/api/shoes/").json()
    
    assert len(response) == len(client.app.state.shoes)
    assert set([shoe["id"] for shoe in response]) == set([shoe.id for shoe in client.app.state.shoes])

       
@pytest.mark.parametrize("shoe_id", [1, 2, 3, 999])
def test_get_shoe(shoe_id, client):
    """
    Test API for fetching a specific shoe.\n
    Should return the shoe if it exists, otherwise should return a 404.
    """
    response = client.get(f"/api/shoes/{shoe_id}")
    response_data = response.json()
    
    match shoe_id:
        case 999:
            assert response.status_code == 404
            assert "shoe not found" in response_data["detail"].lower()
        case _:
            assert response.status_code == 200
            actual_shoe = next((shoe for shoe in client.app.state.shoes if shoe.id == shoe_id), None)
            if not actual_shoe:
                pytest.fail(reason=f"Shoe ID '{shoe_id}' not found in DB, although it was created.")
            assert response_data["id"] == actual_shoe.id
            assert response_data["brand"] == actual_shoe.brand.name
            assert response_data["model"] == actual_shoe.model
            assert response_data["weight_g"] == actual_shoe.weight_g
            assert response_data["heel_stack_mm"] == actual_shoe.heel_stack_mm
            assert response_data["forefoot_stack_mm"] == actual_shoe.forefoot_stack_mm
            assert response_data["drop_mm"] == actual_shoe.drop_mm
            assert response_data["use_case"] == (actual_shoe.use_case.value if actual_shoe.use_case else None)
            assert response_data["terrain"] == actual_shoe.terrain
            assert response_data["plate"] == (actual_shoe.plate.value if actual_shoe.plate else None)
            assert response_data["cushion"] == (actual_shoe.cushion.value if actual_shoe.cushion else None)
            assert response_data["responsiveness"] == (actual_shoe.responsiveness.value if actual_shoe.responsiveness else None)


def test_recommendation_api_returns_results_in_descending_order(client):
    """
    Verify the recommendation API returns recommendations in descending order w.r.t score.
    """
    
    shoe_preferences = {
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
    }
    response = client.post("/api/recommendations", json=shoe_preferences)
    assert response.status_code == 200
    
    shoe_recommendations = response.json()["recommendations"]
    assert shoe_recommendations == sorted(shoe_recommendations, key=lambda shoe: shoe["score"], reverse=True)

