from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.participant import Participant
from app.models.trip import Trip
from app.schemas.participant import ParticipantCreate
from app.schemas.preference import PreferenceWrite
from app.schemas.trip import TripCreate, TripUpdate


def list_trips(db: Session) -> list[Trip]:
    return list(
        db.scalars(select(Trip).options(selectinload(Trip.participants).selectinload(Participant.preferences))
                   .order_by(Trip.start_date, Trip.id)).unique()
    )


def get_trip(db: Session, trip_id: int) -> Trip | None:
    return db.scalar(
        select(Trip).where(Trip.id == trip_id)
        .options(selectinload(Trip.participants).selectinload(Participant.preferences))
    )


def create_trip(db: Session, data: TripCreate) -> Trip:
    trip = Trip(**data.model_dump())
    db.add(trip)
    db.commit()
    return get_trip(db, trip.id)


def update_trip(db: Session, trip: Trip, data: TripUpdate) -> Trip:
    updates = data.model_dump(exclude_unset=True)
    fields = {
        "name": trip.name,
        "destination": trip.destination,
        "start_date": trip.start_date,
        "end_date": trip.end_date,
    } | updates
    if fields["end_date"] < fields["start_date"]:
        raise ValueError("end_date must be on or after start_date")
    for key, value in updates.items():
        setattr(trip, key, value)
    db.commit()
    return get_trip(db, trip.id)


def delete_trip(db: Session, trip: Trip) -> None:
    db.delete(trip)
    db.commit()


def add_participant(db: Session, trip: Trip, data: ParticipantCreate) -> Participant:
    participant = Participant(trip_id=trip.id, **data.model_dump())
    db.add(participant)
    db.commit()
    return db.scalar(
        select(Participant).where(Participant.id == participant.id)
        .options(selectinload(Participant.preferences))
    )


def get_participant(db: Session, trip_id: int, participant_id: int) -> Participant | None:
    return db.scalar(
        select(Participant).where(Participant.trip_id == trip_id, Participant.id == participant_id)
        .options(selectinload(Participant.preferences))
    )


def remove_participant(db: Session, participant: Participant) -> None:
    db.delete(participant)
    db.commit()


def save_preferences(db: Session, participant: Participant, data: PreferenceWrite):
    values = data.model_dump(exclude={"unavailable_dates"})
    values["unavailable_dates"] = [
        {
            "start_date": date_range.start_date.isoformat(),
            "end_date": date_range.end_date.isoformat(),
        }
        for date_range in data.unavailable_dates
    ]
    if participant.preferences is None:
        from app.models.preference import TravelPreference

        participant.preferences = TravelPreference(**values)
    else:
        for key, value in values.items():
            setattr(participant.preferences, key, value)
    db.commit()
    db.refresh(participant)
    return participant.preferences


def dashboard_summary(db: Session) -> dict:
    today = date.today()
    total = db.scalar(select(func.count(Trip.id))) or 0
    participants = db.scalar(select(func.count(Participant.id))) or 0
    upcoming = list(
        db.scalars(
            select(Trip).where(Trip.end_date >= today).options(selectinload(Trip.participants))
            .order_by(Trip.start_date).limit(4)
        ).unique()
    )
    recent = list(
        db.scalars(
            select(Trip).options(selectinload(Trip.participants))
            .order_by(Trip.created_at.desc(), Trip.id.desc()).limit(3)
        ).unique()
    )
    def summary(trip: Trip) -> dict:
        return {
            "id": trip.id,
            "name": trip.name,
            "destination": trip.destination,
            "start_date": trip.start_date,
            "end_date": trip.end_date,
            "participant_count": len(trip.participants),
        }

    return {
        "total_trips": total,
        "upcoming_count": db.scalar(select(func.count(Trip.id)).where(Trip.end_date >= today)) or 0,
        "participant_count": participants,
        "upcoming_trips": [summary(trip) for trip in upcoming],
        "recently_created": [summary(trip) for trip in recent],
    }
