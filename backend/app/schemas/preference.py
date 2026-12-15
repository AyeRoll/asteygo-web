from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PreferenceWrite(BaseModel):
    budget_min: int | None = Field(default=None, ge=0, le=1_000_000)
    budget_max: int | None = Field(default=None, ge=0, le=1_000_000)
    available_from: date | None = None
    available_to: date | None = None
    preferred_destinations: list[str] = Field(default_factory=list, max_length=20)
    activities: list[str] = Field(default_factory=list, max_length=30)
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
