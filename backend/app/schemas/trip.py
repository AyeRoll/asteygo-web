from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TripFields(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    destination: str = Field(min_length=2, max_length=120)
    start_date: date
    end_date: date
    description: str = Field(default="", max_length=2000)

    @model_validator(mode="after")
    def dates_are_ordered(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class TripCreate(TripFields):
    pass


class TripUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    destination: str | None = Field(default=None, min_length=2, max_length=120)
    start_date: date | None = None
    end_date: date | None = None
    description: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def update_values_are_not_null(self):
        for field in ("name", "destination", "start_date", "end_date", "description"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class ParticipantRead(BaseModel):
    id: int
    trip_id: int
    name: str
    email: str
    preferences: "PreferenceRead | None" = None

    model_config = ConfigDict(from_attributes=True)


class TripRead(BaseModel):
    id: int
    name: str
    destination: str
    start_date: date
    end_date: date
    description: str
    created_at: datetime
    participant_count: int = 0
    participants: list[ParticipantRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class TripSummary(BaseModel):
    id: int
    name: str
    destination: str
    start_date: date
    end_date: date
    participant_count: int

    model_config = ConfigDict(from_attributes=True)


class DashboardSummary(BaseModel):
    total_trips: int
    upcoming_count: int
    participant_count: int
    upcoming_trips: list[TripSummary]
    recently_created: list[TripSummary]


from app.schemas.preference import PreferenceRead  # noqa: E402

ParticipantRead.model_rebuild()
