from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from app.engine.contracts import Destination, Traveler, TravelWindow


def test_optimizer_domain_contracts_are_immutable_plain_data():
    traveler = Traveler(
        id="maya",
        name="Maya",
        max_budget=1200,
        preferred_activities=("food", "hiking"),
    )
    assert traveler.max_budget == 1200
    assert Destination(id="lisbon", name="Lisbon").name == "Lisbon"
    assert TravelWindow(
        id="june",
        start_date=date(2027, 6, 1),
        end_date=date(2027, 6, 7),
    ).end_date == date(2027, 6, 7)
    with pytest.raises(FrozenInstanceError):
        traveler.max_budget = 900
