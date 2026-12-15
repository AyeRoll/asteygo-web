"""Plain-data interfaces for recommendation algorithms; intentionally framework-free."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class PreferenceProfile:
    budget_min: int | None = None
    budget_max: int | None = None
    available_from: date | None = None
    available_to: date | None = None
    preferred_destinations: tuple[str, ...] = ()
    activities: tuple[str, ...] = ()
    accommodation: str = ""
    transportation: str = ""
    dealbreakers: tuple[str, ...] = ()


@dataclass(frozen=True)
class CandidateDestination:
    name: str
    estimated_cost: int | None = None
    suggested_start: date | None = None
    suggested_end: date | None = None
    activities: tuple[str, ...] = ()


@dataclass(frozen=True)
class ConstraintResult:
    satisfied: bool
    reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScoreResult:
    score: float
    reasons: tuple[str, ...] = ()


class HardConstraintEvaluator(Protocol):
    def evaluate(self, preferences: tuple[PreferenceProfile, ...], candidate: CandidateDestination) -> ConstraintResult: ...


class SoftPreferenceScorer(Protocol):
    def score(self, preferences: tuple[PreferenceProfile, ...], candidate: CandidateDestination) -> ScoreResult: ...


class CompatibilityScorer(Protocol):
    def score(self, preferences: tuple[PreferenceProfile, ...]) -> ScoreResult: ...


class DestinationRecommender(Protocol):
    def recommend(
        self, preferences: tuple[PreferenceProfile, ...], candidates: tuple[CandidateDestination, ...]
    ) -> tuple[CandidateDestination, ...]: ...
