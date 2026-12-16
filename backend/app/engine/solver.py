"""CP-SAT group itinerary solver with hard feasibility and auditable output."""

from collections import defaultdict
from math import isfinite
from time import perf_counter

from ortools.sat.python import cp_model

from app.engine.contracts import (
    AccommodationOption,
    Destination,
    OptimizationProblem,
    OptimizationResult,
    Traveler,
    TravelerPlan,
    TravelWindow,
    TransportationOption,
)

_SATISFACTION_SCALE = 1_000


def _normalized(values: tuple[str, ...]) -> set[str]:
    return {value.strip().casefold() for value in values if value.strip()}


def _overlaps(start_a, end_a, start_b, end_b) -> bool:
    return start_a <= end_b and start_b <= end_a


def _is_available(traveler: Traveler, window: TravelWindow) -> bool:
    if traveler.available_from and window.start_date < traveler.available_from:
        return False
    if traveler.available_to and window.end_date > traveler.available_to:
        return False
    return not any(
        _overlaps(window.start_date, window.end_date, unavailable_start, unavailable_end)
        for unavailable_start, unavailable_end in traveler.unavailable_dates
    )


def _fit_score(
    traveler: Traveler,
    destination: Destination,
    accommodation: AccommodationOption,
    transportation: TransportationOption,
) -> tuple[int, tuple[str, ...]]:
    score = 0
    reasons: list[str] = []

    if destination.id.casefold() in _normalized(traveler.preferred_destinations):
        score += 25
        reasons.append(f"{destination.name} is a preferred destination for {traveler.name}.")
    elif traveler.preferred_destinations:
        reasons.append(f"{destination.name} is not on {traveler.name}'s preferred destination list.")

    preferred_activities = _normalized(traveler.preferred_activities)
    if preferred_activities:
        matched = sorted(preferred_activities & _normalized(destination.activities))
        score += round(25 * len(matched) / len(preferred_activities))
        if matched:
            reasons.append(f"Activities match: {', '.join(matched)}.")
        else:
            reasons.append(f"No preferred activities match for {traveler.name}.")

    if _normalized(traveler.preferred_accommodation_tags) & _normalized(accommodation.tags):
        score += 25
        reasons.append(f"{accommodation.id} matches accommodation preferences.")

    if transportation.mode.casefold() in _normalized(traveler.preferred_transport_modes):
        score += 25
        reasons.append(f"{transportation.mode} matches transportation preferences.")
    return score, tuple(reasons)


def _cost_for_window(base_cost: int, window_costs: tuple[tuple[str, int], ...], window_id: str) -> int:
    return dict(window_costs).get(window_id, base_cost)


def solve(problem: OptimizationProblem) -> OptimizationResult:
    """Find a feasible group itinerary and prove optimality within the time limit."""
    started = perf_counter()
    model = cp_model.CpModel()
    accommodations_by_destination: dict[str, list[AccommodationOption]] = defaultdict(list)
    transport_by_destination: dict[str, list[TransportationOption]] = defaultdict(list)
    for item in problem.accommodations:
        accommodations_by_destination[item.destination_id].append(item)
    for item in problem.transportation:
        transport_by_destination[item.destination_id].append(item)

    destination_vars = {item.id: model.new_bool_var(f"destination_{i}") for i, item in enumerate(problem.destinations)}
    window_vars = {item.id: model.new_bool_var(f"window_{i}") for i, item in enumerate(problem.travel_windows)}
    model.add_exactly_one(destination_vars.values())
    model.add_exactly_one(window_vars.values())

    choices: dict[tuple[str, str, str, str, str], cp_model.IntVar] = {}
    choice_scores: dict[tuple[str, str, str, str, str], tuple[int, tuple[str, ...]]] = {}
    traveler_choices: dict[str, list[cp_model.IntVar]] = defaultdict(list)
    traveler_destination_choices: dict[tuple[str, str], list[cp_model.IntVar]] = defaultdict(list)
    traveler_window_choices: dict[tuple[str, str], list[cp_model.IntVar]] = defaultdict(list)
    accommodation_assignments: dict[str, list[cp_model.IntVar]] = defaultdict(list)
    transport_assignments: dict[str, list[cp_model.IntVar]] = defaultdict(list)
    objective_terms = []

    for traveler_index, traveler in enumerate(problem.travelers):
        for destination_index, destination in enumerate(problem.destinations):
            if destination.id.casefold() in _normalized(traveler.excluded_destinations):
                continue
            for window_index, window in enumerate(problem.travel_windows):
                if not _is_available(traveler, window):
                    continue
                for accommodation_index, accommodation in enumerate(
                    accommodations_by_destination[destination.id]
                ):
                    if (
                        traveler.required_accommodation_tags
                        and not _normalized(traveler.required_accommodation_tags) <= _normalized(accommodation.tags)
                    ):
                        continue
                    for transport_index, transport in enumerate(transport_by_destination[destination.id]):
                        if transport.mode.casefold() in _normalized(traveler.excluded_transport_modes):
                            continue
                        cost = _cost_for_window(
                            accommodation.cost_per_traveler, accommodation.window_costs, window.id
                        ) + _cost_for_window(transport.cost_per_traveler, transport.window_costs, window.id)
                        if cost > traveler.max_budget:
                            continue
                        key = (traveler.id, destination.id, window.id, accommodation.id, transport.id)
                        variable = model.new_bool_var(
                            f"x_{traveler_index}_{destination_index}_{window_index}_{accommodation_index}_{transport_index}"
                        )
                        score, reasons = _fit_score(traveler, destination, accommodation, transport)
                        choices[key] = variable
                        choice_scores[key] = score, reasons
                        traveler_choices[traveler.id].append(variable)
                        traveler_destination_choices[(traveler.id, destination.id)].append(variable)
                        traveler_window_choices[(traveler.id, window.id)].append(variable)
                        accommodation_assignments[accommodation.id].append(variable)
                        transport_assignments[transport.id].append(variable)
                        model.add(variable <= destination_vars[destination.id])
                        model.add(variable <= window_vars[window.id])
                        objective_terms.append(variable * (score * _SATISFACTION_SCALE - cost))
        model.add_exactly_one(traveler_choices[traveler.id])

    for destination in problem.destinations:
        for traveler in problem.travelers:
            assigned = traveler_destination_choices[(traveler.id, destination.id)]
            model.add(sum(assigned) == destination_vars[destination.id])

    for window in problem.travel_windows:
        for traveler in problem.travelers:
            assigned = traveler_window_choices[(traveler.id, window.id)]
            model.add(sum(assigned) == window_vars[window.id])

    for option in problem.accommodations:
        model.add(sum(accommodation_assignments[option.id]) <= option.capacity)
    for option in problem.transportation:
        model.add(sum(transport_assignments[option.id]) <= option.capacity)

    model.maximize(sum(objective_terms))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = problem.time_limit_seconds
    solver.parameters.num_search_workers = 1
    status_code = solver.solve(model)
    elapsed_ms = round((perf_counter() - started) * 1000)
    status = solver.status_name(status_code)
    if status not in {"OPTIMAL", "FEASIBLE"}:
        explanation = (
            ("No combination satisfies every traveler's hard constraints and the shared lodging/transport capacities.",)
            if status == "INFEASIBLE"
            else ("The solver stopped before finding a feasible itinerary; increase the time limit or reduce the search space.",)
        )
        return OptimizationResult(
            status=status,
            destination_id=None,
            destination_name=None,
            travel_window_id=None,
            start_date=None,
            end_date=None,
            traveler_plans=(),
            total_estimated_cost=None,
            total_satisfaction_score=None,
            objective_value=None,
            best_objective_bound=(
                solver.best_objective_bound
                if status == "UNKNOWN" and isfinite(solver.best_objective_bound)
                else None
            ),
            optimality_gap_percent=None,
            solve_time_ms=elapsed_ms,
            explanation=explanation,
        )

    chosen_destination = next(
        item for item in problem.destinations if solver.value(destination_vars[item.id])
    )
    chosen_window = next(item for item in problem.travel_windows if solver.value(window_vars[item.id]))
    accommodation_by_id = {item.id: item for item in problem.accommodations}
    transportation_by_id = {item.id: item for item in problem.transportation}
    plans = []
    for traveler in problem.travelers:
        key = next(key for key, variable in choices.items() if key[0] == traveler.id and solver.value(variable))
        _, _, _, accommodation_id, transport_id = key
        score, reasons = choice_scores[key]
        accommodation = accommodation_by_id[accommodation_id]
        transport = transportation_by_id[transport_id]
        chosen_accommodation_cost = _cost_for_window(
            accommodation.cost_per_traveler, accommodation.window_costs, chosen_window.id
        )
        chosen_transport_cost = _cost_for_window(
            transport.cost_per_traveler, transport.window_costs, chosen_window.id
        )
        plans.append(
            TravelerPlan(
                traveler_id=traveler.id,
                traveler_name=traveler.name,
                accommodation_id=accommodation_id,
                transportation_id=transport_id,
                estimated_cost=chosen_accommodation_cost + chosen_transport_cost,
                satisfaction_score=score,
                explanation=reasons,
            )
        )

    total_cost = sum(plan.estimated_cost for plan in plans)
    total_score = sum(plan.satisfaction_score for plan in plans)
    objective_value = total_score * _SATISFACTION_SCALE - total_cost
    bound = solver.best_objective_bound
    gap = (
        0.0 if status == "OPTIMAL"
        else max(0.0, (bound - objective_value) / max(1, abs(objective_value)) * 100)
    )
    reasons = [
        f"{total_score} preference points across {len(plans)} travelers; each point is worth {_SATISFACTION_SCALE} objective units.",
        f"Estimated group cost is ${total_cost:,}; the objective subtracts one unit per estimated dollar.",
    ]
    if status == "OPTIMAL":
        reasons.append("CP-SAT proved this is a global optimum for the submitted options and constraints.")
    else:
        reasons.append(f"CP-SAT stopped with a {gap:.2f}% relative optimality gap.")
    return OptimizationResult(
        status=status,
        destination_id=chosen_destination.id,
        destination_name=chosen_destination.name,
        travel_window_id=chosen_window.id,
        start_date=chosen_window.start_date,
        end_date=chosen_window.end_date,
        traveler_plans=tuple(plans),
        total_estimated_cost=total_cost,
        total_satisfaction_score=total_score,
        objective_value=objective_value,
        best_objective_bound=bound,
        optimality_gap_percent=gap,
        solve_time_ms=elapsed_ms,
        explanation=tuple(reasons),
    )
