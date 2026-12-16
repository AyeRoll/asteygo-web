from datetime import date, timedelta


def trip_payload(**overrides):
    today = date.today()
    payload = {
        "name": "City break",
        "destination": "Kyoto, Japan",
        "start_date": (today + timedelta(days=10)).isoformat(),
        "end_date": (today + timedelta(days=14)).isoformat(),
        "description": "A few slow days together.",
    }
    return payload | overrides


def test_trip_crud_and_dashboard(client):
    created = client.post("/api/v1/trips", json=trip_payload())
    assert created.status_code == 201
    trip_id = created.json()["id"]
    assert created.json()["participant_count"] == 0

    listed = client.get("/api/v1/trips")
    assert listed.status_code == 200
    assert listed.json()[0]["destination"] == "Kyoto, Japan"
    assert client.get("/api/v1/dashboard/summary").json()["total_trips"] == 1

    updated = client.patch(f"/api/v1/trips/{trip_id}", json={"name": "Kyoto together"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Kyoto together"
    assert client.delete(f"/api/v1/trips/{trip_id}").status_code == 204
    assert client.get(f"/api/v1/trips/{trip_id}").status_code == 404


def test_trip_dates_are_validated(client):
    payload = trip_payload(start_date="2027-06-10", end_date="2027-06-09")
    assert client.post("/api/v1/trips", json=payload).status_code == 422


def test_participants_preferences_and_cascade(client):
    trip = client.post("/api/v1/trips", json=trip_payload()).json()
    url = f"/api/v1/trips/{trip['id']}/participants"
    response = client.post(url, json={"name": "Riley Hart", "email": "riley@example.test"})
    assert response.status_code == 201
    participant_id = response.json()["id"]

    preference_url = f"{url}/{participant_id}/preferences"
    preferences = client.put(
        preference_url,
        json={
            "budget_min": 500,
            "budget_max": 1400,
            "unavailable_dates": [{"start_date": "2027-07-01", "end_date": "2027-07-03"}],
            "activities": ["food", "walking"],
            "preferred_destinations": ["Japan"],
            "excluded_destinations": ["France"],
            "required_accommodation_tags": ["accessible"],
            "excluded_transport_modes": ["overnight"],
            "dealbreakers": ["No red-eye flights"],
        },
    )
    assert preferences.status_code == 200
    assert preferences.json()["budget_max"] == 1400
    assert preferences.json()["excluded_destinations"] == ["France"]
    assert preferences.json()["unavailable_dates"] == [
        {"start_date": "2027-07-01", "end_date": "2027-07-03"}
    ]
    assert preferences.json()["required_accommodation_tags"] == ["accessible"]
    assert preferences.json()["excluded_transport_modes"] == ["overnight"]
    assert client.get(f"/api/v1/trips/{trip['id']}").json()["participants"][0]["preferences"]["activities"] == [
        "food", "walking"
    ]
    assert client.put(preference_url, json={"budget_min": 1500, "budget_max": 1000}).status_code == 422
    assert client.delete(f"{url}/{participant_id}").status_code == 204
    assert client.get(f"/api/v1/trips/{trip['id']}").json()["participants"] == []


def test_missing_trip_returns_not_found(client):
    assert client.get("/api/v1/trips/999").status_code == 404
