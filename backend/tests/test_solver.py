from datetime import date, timedelta
from itertools import product

from app.engine.contracts import (
    AccommodationOption,
    Destination,
    OptimizationProblem,
    Traveler,
    TravelWindow,
    TransportationOption,
)
from app.engine.solver import solve


def small_problem():
    return OptimizationProblem(
        travelers=(
            Traveler(
                id="maya",
                name="Maya",
                max_budget=1_000,
                preferred_destinations=("coast",),
                preferred_activities=("food", "coast"),
                preferred_accommodation_tags=("central",),
                preferred_transport_modes=("rail",),
            ),
            Traveler(
                id="theo",
                name="Theo",
                max_budget=850,
                preferred_destinations=("mountain",),
                preferred_activities=("hiking",),
                required_accommodation_tags=("quiet",),
                preferred_transport_modes=("rail",),
            ),
        ),
        destinations=(
            Destination(id="coast", name="Coast", activities=("food", "coast")),
            Destination(id="mountain", name="Mountain", activities=("hiking",)),
        ),
        travel_windows=(
            TravelWindow(id="june", start_date=date(2027, 6, 1), end_date=date(2027, 6, 7)),
            TravelWindow(id="july", start_date=date(2027, 7, 1), end_date=date(2027, 7, 7)),
        ),
        accommodations=(
            AccommodationOption(
                id="coast-central",
                destination_id="coast",
                capacity=2,
                cost_per_traveler=400,
                tags=("central", "quiet"),
                window_costs=(("july", 300),),
            ),
            AccommodationOption(
                id="coast-budget",
                destination_id="coast",
                capacity=2,
                cost_per_traveler=250,
                tags=("shared",),
            ),
            AccommodationOption(
                id="mountain-quiet",
                destination_id="mountain",
                capacity=1,
                cost_per_traveler=350,
                tags=("quiet",),
            ),
            AccommodationOption(
                id="mountain-central",
                destination_id="mountain",
                capacity=2,
                cost_per_traveler=450,
                tags=("central",),
            ),
        ),
        transportation=(
            TransportationOption(
                id="coast-rail", destination_id="coast", mode="rail", capacity=2,
                cost_per_traveler=100, window_costs=(("july", 50),),
            ),
            TransportationOption(
                id="coast-direct", destination_id="coast", mode="direct", capacity=2,
                cost_per_traveler=60,
            ),
            TransportationOption(
                id="mountain-rail", destination_id="mountain", mode="rail", capacity=2,
                cost_per_traveler=150,
            ),
            TransportationOption(
                id="mountain-direct", destination_id="mountain", mode="direct", capacity=2,
                cost_per_traveler=80,
            ),
        ),
    )


def exhaustive_objective(problem):
    feasible = []
    for destination in problem.destinations:
        for window in problem.travel_windows:
            per_traveler_options = []
            for traveler in problem.travelers:
                options = []
                if traveler.excluded_destinations and destination.id in traveler.excluded_destinations:
                    per_traveler_options.append([])
                    continue
                if traveler.available_from and window.start_date < traveler.available_from:
                    per_traveler_options.append([])
                    continue
                if traveler.available_to and window.end_date > traveler.available_to:
                    per_traveler_options.append([])
                    continue
                if any(
                    start <= window.end_date and window.start_date <= end
                    for start, end in traveler.unavailable_dates
                ):
                    per_traveler_options.append([])
                    continue
                for stay in problem.accommodations:
                    if stay.destination_id != destination.id:
                        continue
                    if traveler.required_accommodation_tags and not set(
                        traveler.required_accommodation_tags
                    ) <= set(stay.tags):
                        continue
                    stay_cost = dict(stay.window_costs).get(window.id, stay.cost_per_traveler)
                    for transport in problem.transportation:
                        if transport.destination_id != destination.id:
                            continue
                        if transport.mode in traveler.excluded_transport_modes:
                            continue
                        cost = stay_cost + dict(transport.window_costs).get(
                            window.id, transport.cost_per_traveler
                        )
                        if cost > traveler.max_budget:
                            continue
                        score = 0
                        if destination.id in traveler.preferred_destinations:
                            score += 25
                        if traveler.preferred_activities:
                            matched = set(traveler.preferred_activities) & set(destination.activities)
                            score += round(
                                25 * len(matched) / len(set(traveler.preferred_activities))
                            )
                        if set(traveler.preferred_accommodation_tags) & set(stay.tags):
                            score += 25
                        if transport.mode in traveler.preferred_transport_modes:
                            score += 25
                        options.append((stay, transport, cost, score))
                per_traveler_options.append(options)
            if any(not options for options in per_traveler_options):
                continue
            for assignments in product(*per_traveler_options):
                if any(
                    sum(stay.id == option.id for stay, *_ in assignments) > option.capacity
                    for option in problem.accommodations
                ):
                    continue
                if any(
                    sum(transport.id == option.id for _, transport, *_ in assignments) > option.capacity
                    for option in problem.transportation
                ):
                    continue
                total_cost = sum(cost for _, _, cost, _ in assignments)
                total_score = sum(score for _, _, _, score in assignments)
                feasible.append(total_score * 1_000 - total_cost)
    return max(feasible) if feasible else None


def test_cp_sat_matches_exhaustive_optimum_for_small_instance():
    problem = small_problem()
    result = solve(problem)
    assert result.status == "OPTIMAL"
    assert result.objective_value == exhaustive_objective(problem)
    assert result.optimality_gap_percent == 0
    assert len(result.traveler_plans) == len(problem.travelers)
    assert result.destination_id == "coast"
    assert result.travel_window_id == "july"


def test_infeasible_result_explains_hard_constraint_conflict():
    problem = small_problem()
    traveler = problem.travelers[0]
    impossible = OptimizationProblem(
        travelers=(Traveler(**{**traveler.__dict__, "max_budget": 1}),),
        destinations=problem.destinations,
        travel_windows=problem.travel_windows,
        accommodations=problem.accommodations,
        transportation=problem.transportation,
    )
    result = solve(impossible)
    assert result.status == "INFEASIBLE"
    assert result.destination_id is None
    assert result.optimality_gap_percent is None
    assert "hard constraints" in result.explanation[0]


def test_unavailable_dates_and_dealbreakers_are_hard_constraints():
    problem = small_problem()
    base = problem.travelers[0]
    traveler = Traveler(
        **{
            **base.__dict__,
            "available_from": date(2027, 7, 1),
            "available_to": date(2027, 7, 31),
            "unavailable_dates": ((date(2027, 6, 1), date(2027, 6, 7)),),
            "excluded_destinations": ("coast",),
        }
    )
    problem = OptimizationProblem(
        travelers=(traveler,),
        destinations=problem.destinations,
        travel_windows=problem.travel_windows,
        accommodations=problem.accommodations,
        transportation=problem.transportation,
    )
    result = solve(problem)
    assert result.status == "OPTIMAL"
    assert result.destination_id == "mountain"
    assert result.travel_window_id == "july"


def test_group_capacity_constraints_apply_to_each_travel_arrangement():
    problem = small_problem()
    result = solve(problem)
    allocations = {plan.accommodation_id for plan in result.traveler_plans}
    accommodation_by_id = {option.id: option for option in problem.accommodations}
    for option_id in allocations:
        assigned = sum(plan.accommodation_id == option_id for plan in result.traveler_plans)
        assert assigned <= accommodation_by_id[option_id].capacity


def test_insufficient_shared_accommodation_capacity_makes_problem_infeasible():
    problem = small_problem()
    travelers = tuple(
        Traveler(**{**traveler.__dict__, "required_accommodation_tags": ("quiet",)})
        for traveler in problem.travelers
    )
    constrained = OptimizationProblem(
        travelers=travelers,
        destinations=(problem.destinations[0],),
        travel_windows=(problem.travel_windows[0],),
        accommodations=(AccommodationOption(
            id="one-room",
            destination_id="coast",
            capacity=1,
            cost_per_traveler=100,
            tags=("quiet",),
        ),),
        transportation=(problem.transportation[0],),
    )
    assert solve(constrained).status == "INFEASIBLE"


def test_window_specific_price_can_change_the_optimal_dates():
    problem = small_problem()
    travelers = tuple(
        Traveler(**{**traveler.__dict__, "preferred_destinations": ()})
        for traveler in problem.travelers
    )
    result = solve(OptimizationProblem(
        travelers=travelers,
        destinations=(problem.destinations[0],),
        travel_windows=problem.travel_windows,
        accommodations=(problem.accommodations[0],),
        transportation=(problem.transportation[0],),
    ))
    assert result.status == "OPTIMAL"
    assert result.travel_window_id == "july"
    assert result.total_estimated_cost == 700
