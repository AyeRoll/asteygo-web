"""Reproducible synthetic scale benchmark for the CP-SAT itinerary model."""

import argparse
import json
from datetime import date, timedelta

from app.engine.contracts import (
    AccommodationOption,
    Destination,
    OptimizationProblem,
    Traveler,
    TravelWindow,
    TransportationOption,
)
from app.engine.solver import solve


def build_benchmark_problem(
    traveler_count: int = 20,
    destination_count: int = 30,
    window_count: int = 12,
    time_limit_seconds: float = 10,
) -> OptimizationProblem:
    start = date(2027, 1, 1)
    travelers = tuple(
        Traveler(
            id=f"traveler-{i:02}",
            name=f"Traveler {i:02}",
            max_budget=2_000,
            available_from=start,
            available_to=start + timedelta(days=700),
            preferred_destinations=(f"destination-{i % destination_count:02}",),
            preferred_activities=(("food", "coast") if i % 2 else ("hiking", "culture")),
            preferred_accommodation_tags=("quiet",) if i % 3 == 0 else ("central",),
            preferred_transport_modes=("rail",) if i % 2 else ("direct",),
        )
        for i in range(traveler_count)
    )
    destinations = tuple(
        Destination(
            id=f"destination-{i:02}",
            name=f"Synthetic destination {i:02}",
            activities=("food", "coast") if i % 2 else ("hiking", "culture"),
        )
        for i in range(destination_count)
    )
    windows = tuple(
        TravelWindow(
            id=f"window-{i:02}",
            start_date=start + timedelta(days=i * 30),
            end_date=start + timedelta(days=i * 30 + 6),
        )
        for i in range(window_count)
    )
    accommodations = tuple(
        AccommodationOption(
            id=f"stay-{destination_index:02}-{option}",
            destination_id=f"destination-{destination_index:02}",
            capacity=(
                max(1, traveler_count // 2 - 1)
                if option == 0
                else max(1, traveler_count - max(1, traveler_count // 2 - 1))
            ),
            cost_per_traveler=350 + option * 50,
            tags=("quiet",) if option == 0 else ("central",),
            window_costs=tuple(
                (window.id, 350 + option * 50 + window_index * (destination_index % 4 + 1))
                for window_index, window in enumerate(windows)
            ),
        )
        for destination_index in range(destination_count)
        for option in range(2)
    )
    transportation = tuple(
        TransportationOption(
            id=f"transport-{destination_index:02}-{option}",
            destination_id=f"destination-{destination_index:02}",
            mode="rail" if option == 0 else "direct",
            capacity=(
                max(1, traveler_count // 2 - 2)
                if option == 0
                else max(1, traveler_count - max(1, traveler_count // 2 - 2))
            ),
            cost_per_traveler=100 + option * 25,
            window_costs=tuple(
                (window.id, 100 + option * 25 + window_index * (destination_index % 3 + 1))
                for window_index, window in enumerate(windows)
            ),
        )
        for destination_index in range(destination_count)
        for option in range(2)
    )
    return OptimizationProblem(
        travelers=travelers,
        destinations=destinations,
        travel_windows=windows,
        accommodations=accommodations,
        transportation=transportation,
        time_limit_seconds=time_limit_seconds,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time-limit", type=float, default=10, help="CP-SAT limit per scenario (1–30 seconds)")
    args = parser.parse_args()
    if not 0 < args.time_limit <= 30:
        parser.error("--time-limit must be greater than 0 and no more than 30 seconds")

    results = []
    for dimensions in ((10, 15, 6), (20, 30, 12)):
        problem = build_benchmark_problem(*dimensions, time_limit_seconds=args.time_limit)
        result = solve(problem)
        results.append(
            {
                "travelers": len(problem.travelers),
                "destinations": len(problem.destinations),
                "travel_windows": len(problem.travel_windows),
                "potential_assignments": (
                    len(problem.travelers)
                    * len(problem.travel_windows)
                    * sum(4 for _ in problem.destinations)
                ),
                "status": result.status,
                "solve_time_ms": result.solve_time_ms,
                "objective_value": result.objective_value,
                "best_objective_bound": result.best_objective_bound,
                "optimality_gap_percent": result.optimality_gap_percent,
            }
        )
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
