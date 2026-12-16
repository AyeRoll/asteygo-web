from datetime import date, timedelta


def valid_problem():
    start = date.today() + timedelta(days=30)
    return {
        "travelers": [
            {
                "id": "maya",
                "name": "Maya",
                "max_budget": 1000,
                "preferred_destinations": ["coast"],
                "preferred_activities": ["FOOD"],
                "preferred_accommodation_tags": ["CENTRAL"],
                "preferred_transport_modes": ["RAIL"],
            }
        ],
        "destinations": [
            {"id": "coast", "name": "Coast", "activities": ["food", "coast"]},
            {"id": "mountain", "name": "Mountain", "activities": ["hiking"]},
        ],
        "travel_windows": [
            {"id": "june", "start_date": start.isoformat(), "end_date": (start + timedelta(days=6)).isoformat()},
        ],
        "accommodations": [
            {
                "id": "coast-stay",
                "destination_id": "coast",
                "capacity": 4,
                "cost_per_traveler": 400,
                "tags": ["central", "quiet"],
            },
            {
                "id": "mountain-stay",
                "destination_id": "mountain",
                "capacity": 4,
                "cost_per_traveler": 300,
                "tags": ["quiet"],
            },
        ],
        "transportation": [
            {
                "id": "coast-rail",
                "destination_id": "coast",
                "mode": "rail",
                "capacity": 4,
                "cost_per_traveler": 100,
            },
            {
                "id": "mountain-direct",
                "destination_id": "mountain",
                "mode": "direct",
                "capacity": 4,
                "cost_per_traveler": 100,
            },
        ],
    }


def test_solve_endpoint_returns_plan_and_optimality_proof(client):
    response = client.post("/api/v1/optimization/solve", json=valid_problem())
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "OPTIMAL"
    assert result["destination_id"] == "coast"
    assert result["total_estimated_cost"] == 500
    assert result["total_satisfaction_score"] == 100
    assert result["optimality_gap_percent"] == 0
    assert result["traveler_plans"][0]["traveler_id"] == "maya"


def test_solve_endpoint_returns_infeasible_without_fake_recommendation(client):
    problem = valid_problem()
    problem["travelers"][0]["max_budget"] = 10
    response = client.post("/api/v1/optimization/solve", json=problem)
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "INFEASIBLE"
    assert result["destination_id"] is None
    assert result["traveler_plans"] == []


def test_solver_request_rejects_duplicate_ids_and_invalid_references(client):
    problem = valid_problem()
    problem["destinations"][1]["id"] = "coast"
    assert client.post("/api/v1/optimization/solve", json=problem).status_code == 422

    problem = valid_problem()
    problem["accommodations"][0]["destination_id"] = "missing"
    assert client.post("/api/v1/optimization/solve", json=problem).status_code == 422


def test_solver_request_enforces_candidate_count_budget(client):
    problem = valid_problem()
    problem["travelers"] = [
        {"id": f"t{i}", "name": f"Traveler {i}", "max_budget": 1000}
        for i in range(10)
    ]
    problem["destinations"] = [
        {"id": f"d{i}", "name": f"Destination {i}"} for i in range(10)
    ]
    problem["travel_windows"] = [
        {"id": f"w{i}", "start_date": "2027-01-01", "end_date": "2027-01-07"}
        for i in range(11)
    ]
    problem["accommodations"] = [
        {"id": f"a{i}", "destination_id": f"d{i % 10}", "capacity": 10, "cost_per_traveler": 100}
        for i in range(100)
    ]
    problem["transportation"] = [
        {"id": f"t{i}", "destination_id": f"d{i % 10}", "mode": "rail", "capacity": 10, "cost_per_traveler": 50}
        for i in range(100)
    ]
    assert client.post("/api/v1/optimization/solve", json=problem).status_code == 422
