from datetime import date

from pydantic import BaseModel, Field, field_validator, model_validator

from app.engine.contracts import (
    AccommodationOption,
    Destination,
    OptimizationProblem,
    OptimizationResult,
    Traveler,
    TravelWindow,
    TransportationOption,
)


class UnavailableDates(BaseModel):
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def dates_are_ordered(self):
        if self.end_date < self.start_date:
            raise ValueError("unavailable date range end_date must be on or after start_date")
        return self


class TravelerInput(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=100)
    max_budget: int = Field(ge=0, le=10_000_000)
    available_from: date | None = None
    available_to: date | None = None
    unavailable_dates: list[UnavailableDates] = Field(default_factory=list, max_length=30)
    preferred_destinations: list[str] = Field(default_factory=list, max_length=100)
    excluded_destinations: list[str] = Field(default_factory=list, max_length=100)
    preferred_activities: list[str] = Field(default_factory=list, max_length=100)
    required_accommodation_tags: list[str] = Field(default_factory=list, max_length=30)
    preferred_accommodation_tags: list[str] = Field(default_factory=list, max_length=30)
    preferred_transport_modes: list[str] = Field(default_factory=list, max_length=30)
    excluded_transport_modes: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("id", "name")
    @classmethod
    def identity_values_are_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("traveler id and name cannot be blank")
        return value.strip()

    @field_validator(
        "preferred_destinations",
        "excluded_destinations",
        "preferred_activities",
        "required_accommodation_tags",
        "preferred_accommodation_tags",
        "preferred_transport_modes",
        "excluded_transport_modes",
    )
    @classmethod
    def list_values_are_not_blank(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("preference values cannot be blank")
        return values

    @model_validator(mode="after")
    def date_ranges_are_ordered(self):
        if self.available_from and self.available_to and self.available_to < self.available_from:
            raise ValueError("available_to must be on or after available_from")
        return self

    def to_domain(self) -> Traveler:
        return Traveler(
            id=self.id,
            name=self.name,
            max_budget=self.max_budget,
            available_from=self.available_from,
            available_to=self.available_to,
            unavailable_dates=tuple((item.start_date, item.end_date) for item in self.unavailable_dates),
            preferred_destinations=tuple(self.preferred_destinations),
            excluded_destinations=tuple(self.excluded_destinations),
            preferred_activities=tuple(self.preferred_activities),
            required_accommodation_tags=tuple(self.required_accommodation_tags),
            preferred_accommodation_tags=tuple(self.preferred_accommodation_tags),
            preferred_transport_modes=tuple(self.preferred_transport_modes),
            excluded_transport_modes=tuple(self.excluded_transport_modes),
        )


class DestinationInput(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=120)
    activities: list[str] = Field(default_factory=list, max_length=100)

    @field_validator("id", "name")
    @classmethod
    def identity_values_are_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("destination id and name cannot be blank")
        return value.strip()

    @field_validator("activities")
    @classmethod
    def activities_are_not_blank(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("activity values cannot be blank")
        return values

    def to_domain(self) -> Destination:
        return Destination(id=self.id, name=self.name, activities=tuple(self.activities))


class TravelWindowInput(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    start_date: date
    end_date: date

    @field_validator("id")
    @classmethod
    def id_is_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("travel window id cannot be blank")
        return value.strip()

    @model_validator(mode="after")
    def dates_are_ordered(self):
        if self.end_date < self.start_date:
            raise ValueError("window end_date must be on or after start_date")
        return self

    def to_domain(self) -> TravelWindow:
        return TravelWindow(id=self.id, start_date=self.start_date, end_date=self.end_date)


class AccommodationInput(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    destination_id: str = Field(min_length=1, max_length=80)
    capacity: int = Field(ge=1, le=500)
    cost_per_traveler: int = Field(ge=0, le=10_000_000)
    tags: list[str] = Field(default_factory=list, max_length=50)
    window_costs: dict[str, int] = Field(default_factory=dict, max_length=50)

    @field_validator("id", "destination_id")
    @classmethod
    def identifiers_are_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("accommodation identifiers cannot be blank")
        return value.strip()

    @field_validator("tags")
    @classmethod
    def tags_are_not_blank(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("accommodation tags cannot be blank")
        return values

    def to_domain(self) -> AccommodationOption:
        return AccommodationOption(
            id=self.id,
            destination_id=self.destination_id,
            capacity=self.capacity,
            cost_per_traveler=self.cost_per_traveler,
            tags=tuple(self.tags),
            window_costs=tuple(self.window_costs.items()),
        )


class TransportationInput(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    destination_id: str = Field(min_length=1, max_length=80)
    mode: str = Field(min_length=1, max_length=80)
    capacity: int = Field(ge=1, le=500)
    cost_per_traveler: int = Field(ge=0, le=10_000_000)
    window_costs: dict[str, int] = Field(default_factory=dict, max_length=50)

    @field_validator("id", "destination_id", "mode")
    @classmethod
    def transportation_fields_are_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("transportation fields cannot be blank")
        return value.strip()

    def to_domain(self) -> TransportationOption:
        return TransportationOption(
            id=self.id,
            destination_id=self.destination_id,
            mode=self.mode,
            capacity=self.capacity,
            cost_per_traveler=self.cost_per_traveler,
            window_costs=tuple(self.window_costs.items()),
        )


class OptimizationRequest(BaseModel):
    travelers: list[TravelerInput] = Field(min_length=1, max_length=100)
    destinations: list[DestinationInput] = Field(min_length=1, max_length=50)
    travel_windows: list[TravelWindowInput] = Field(min_length=1, max_length=50)
    accommodations: list[AccommodationInput] = Field(min_length=1, max_length=250)
    transportation: list[TransportationInput] = Field(min_length=1, max_length=250)
    time_limit_seconds: float = Field(default=10, gt=0, le=30)

    @model_validator(mode="after")
    def validate_references_and_size(self):
        groups = (
            ("traveler", [item.id for item in self.travelers]),
            ("destination", [item.id for item in self.destinations]),
            ("travel window", [item.id for item in self.travel_windows]),
            ("accommodation", [item.id for item in self.accommodations]),
            ("transportation option", [item.id for item in self.transportation]),
        )
        for label, identifiers in groups:
            if len(identifiers) != len(set(identifiers)):
                raise ValueError(f"{label} identifiers must be unique")
        destination_ids = {item.id for item in self.destinations}
        if any(item.destination_id not in destination_ids for item in self.accommodations):
            raise ValueError("each accommodation must reference a submitted destination")
        if any(item.destination_id not in destination_ids for item in self.transportation):
            raise ValueError("each transportation option must reference a submitted destination")
        window_ids = {item.id for item in self.travel_windows}
        if any(set(item.window_costs) - window_ids for item in self.accommodations + self.transportation):
            raise ValueError("window-specific prices must reference submitted travel windows")
        if any(
            cost < 0 or cost > 10_000_000
            for item in self.accommodations + self.transportation
            for cost in item.window_costs.values()
        ):
            raise ValueError("window-specific costs must be between 0 and 10,000,000")
        combinations_per_destination = sum(
            sum(option.destination_id == destination.id for option in self.accommodations)
            * sum(option.destination_id == destination.id for option in self.transportation)
            for destination in self.destinations
        )
        potential_assignments = (
            len(self.travelers) * len(self.travel_windows) * combinations_per_destination
        )
        if potential_assignments > 100_000:
            raise ValueError("scenario is too large; reduce candidates to at most 100,000 potential assignments")
        return self

    def to_domain(self) -> OptimizationProblem:
        return OptimizationProblem(
            travelers=tuple(item.to_domain() for item in self.travelers),
            destinations=tuple(item.to_domain() for item in self.destinations),
            travel_windows=tuple(item.to_domain() for item in self.travel_windows),
            accommodations=tuple(item.to_domain() for item in self.accommodations),
            transportation=tuple(item.to_domain() for item in self.transportation),
            time_limit_seconds=self.time_limit_seconds,
        )


class TravelerPlanRead(BaseModel):
    traveler_id: str
    traveler_name: str
    accommodation_id: str
    transportation_id: str
    estimated_cost: int
    satisfaction_score: int
    explanation: list[str]


class OptimizationResultRead(BaseModel):
    status: str
    destination_id: str | None
    destination_name: str | None
    travel_window_id: str | None
    start_date: date | None
    end_date: date | None
    traveler_plans: list[TravelerPlanRead]
    total_estimated_cost: int | None
    total_satisfaction_score: int | None
    objective_value: int | None
    best_objective_bound: float | None
    optimality_gap_percent: float | None
    solve_time_ms: int
    explanation: list[str]

    @classmethod
    def from_result(cls, result: OptimizationResult):
        return cls(
            status=result.status,
            destination_id=result.destination_id,
            destination_name=result.destination_name,
            travel_window_id=result.travel_window_id,
            start_date=result.start_date,
            end_date=result.end_date,
            traveler_plans=[
                TravelerPlanRead(
                    traveler_id=plan.traveler_id,
                    traveler_name=plan.traveler_name,
                    accommodation_id=plan.accommodation_id,
                    transportation_id=plan.transportation_id,
                    estimated_cost=plan.estimated_cost,
                    satisfaction_score=plan.satisfaction_score,
                    explanation=list(plan.explanation),
                )
                for plan in result.traveler_plans
            ],
            total_estimated_cost=result.total_estimated_cost,
            total_satisfaction_score=result.total_satisfaction_score,
            objective_value=result.objective_value,
            best_objective_bound=result.best_objective_bound,
            optimality_gap_percent=result.optimality_gap_percent,
            solve_time_ms=result.solve_time_ms,
            explanation=list(result.explanation),
        )
