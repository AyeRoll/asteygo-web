"""Database-independent inputs and outputs for group travel optimization."""

from dataclasses import dataclass
from datetime import date
from typing import Literal


@dataclass(frozen=True)
class Traveler:
    id: str
    name: str
    max_budget: int
    available_from: date | None = None
    available_to: date | None = None
    unavailable_dates: tuple[tuple[date, date], ...] = ()
    preferred_destinations: tuple[str, ...] = ()
    excluded_destinations: tuple[str, ...] = ()
    preferred_activities: tuple[str, ...] = ()
    required_accommodation_tags: tuple[str, ...] = ()
    preferred_accommodation_tags: tuple[str, ...] = ()
    preferred_transport_modes: tuple[str, ...] = ()
    excluded_transport_modes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Destination:
    id: str
    name: str
    activities: tuple[str, ...] = ()


@dataclass(frozen=True)
class TravelWindow:
    id: str
    start_date: date
    end_date: date


@dataclass(frozen=True)
class AccommodationOption:
    id: str
    destination_id: str
    capacity: int
    cost_per_traveler: int
    tags: tuple[str, ...] = ()
    window_costs: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class TransportationOption:
    id: str
    destination_id: str
    mode: str
    capacity: int
    cost_per_traveler: int
    window_costs: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class OptimizationProblem:
    travelers: tuple[Traveler, ...]
    destinations: tuple[Destination, ...]
    travel_windows: tuple[TravelWindow, ...]
    accommodations: tuple[AccommodationOption, ...]
    transportation: tuple[TransportationOption, ...]
    time_limit_seconds: float = 10


@dataclass(frozen=True)
class TravelerPlan:
    traveler_id: str
    traveler_name: str
    accommodation_id: str
    transportation_id: str
    estimated_cost: int
    satisfaction_score: int
    explanation: tuple[str, ...]


@dataclass(frozen=True)
class OptimizationResult:
    status: Literal["OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"]
    destination_id: str | None
    destination_name: str | None
    travel_window_id: str | None
    start_date: date | None
    end_date: date | None
    traveler_plans: tuple[TravelerPlan, ...]
    total_estimated_cost: int | None
    total_satisfaction_score: int | None
    objective_value: int | None
    best_objective_bound: float | None
    optimality_gap_percent: float | None
    solve_time_ms: int
    explanation: tuple[str, ...]
