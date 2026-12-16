from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class UnavailableDateRange(BaseModel):
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def dates_are_ordered(self):
        if self.end_date < self.start_date:
            raise ValueError("unavailable date range end_date must be on or after start_date")
        return self


class PreferenceWrite(BaseModel):
    budget_min: int | None = Field(default=None, ge=0, le=1_000_000)
    budget_max: int | None = Field(default=None, ge=0, le=1_000_000)
    available_from: date | None = None
    available_to: date | None = None
    unavailable_dates: list[UnavailableDateRange] = Field(default_factory=list, max_length=30)
    preferred_destinations: list[str] = Field(default_factory=list, max_length=20)
    activities: list[str] = Field(default_factory=list, max_length=30)
    excluded_destinations: list[str] = Field(default_factory=list, max_length=20)
    required_accommodation_tags: list[str] = Field(default_factory=list, max_length=20)
    excluded_transport_modes: list[str] = Field(default_factory=list, max_length=20)
    accommodation: str = Field(default="", max_length=120)
    transportation: str = Field(default="", max_length=120)
    dealbreakers: list[str] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def preference_ranges_are_ordered(self):
        if self.budget_min is not None and self.budget_max is not None and self.budget_max < self.budget_min:
            raise ValueError("budget_max must be greater than or equal to budget_min")
        if self.available_from and self.available_to and self.available_to < self.available_from:
            raise ValueError("available_to must be on or after available_from")
        return self


class PreferenceRead(PreferenceWrite):
    id: int
    participant_id: int

    model_config = ConfigDict(from_attributes=True)
