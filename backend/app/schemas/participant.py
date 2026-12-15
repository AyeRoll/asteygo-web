from pydantic import BaseModel, ConfigDict, Field


class ParticipantCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(default="", max_length=254)


class ParticipantRead(BaseModel):
    id: int
    trip_id: int
    name: str
    email: str

    model_config = ConfigDict(from_attributes=True)
