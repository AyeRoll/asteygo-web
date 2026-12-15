from dataclasses import FrozenInstanceError

import pytest

from app.engine.contracts import CandidateDestination, ConstraintResult, PreferenceProfile, ScoreResult


def test_engine_contracts_are_immutable_plain_data():
    profile = PreferenceProfile(budget_max=1200, activities=("food", "hiking"))
    assert profile.budget_max == 1200
    assert CandidateDestination(name="Lisbon").name == "Lisbon"
    assert ConstraintResult(satisfied=False, reasons=("over budget",)).reasons == ("over budget",)
    assert ScoreResult(score=0.75).score == 0.75
    with pytest.raises(FrozenInstanceError):
        profile.budget_max = 900
