from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.participant import ParticipantCreate, ParticipantRead
from app.schemas.preference import PreferenceRead, PreferenceWrite
from app.schemas.trip import TripCreate, TripRead, TripUpdate
from app.services import trips as trip_service

router = APIRouter()


def require_trip(db: Session, trip_id: int):
    trip = trip_service.get_trip(db, trip_id)
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return trip


@router.get("", response_model=list[TripRead])
def list_trips(db: Session = Depends(get_db)):
    trips = trip_service.list_trips(db)
    return [dict(id=t.id, name=t.name, destination=t.destination, start_date=t.start_date,
                 end_date=t.end_date, description=t.description, created_at=t.created_at,
                 participant_count=len(t.participants), participants=t.participants) for t in trips]


@router.post("", response_model=TripRead, status_code=status.HTTP_201_CREATED)
def create_trip(data: TripCreate, db: Session = Depends(get_db)):
    trip = trip_service.create_trip(db, data)
    return {**data.model_dump(), "id": trip.id, "created_at": trip.created_at, "participant_count": 0, "participants": []}


@router.get("/{trip_id}", response_model=TripRead)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = require_trip(db, trip_id)
    return {**trip.__dict__, "participant_count": len(trip.participants)}


@router.patch("/{trip_id}", response_model=TripRead)
def update_trip(trip_id: int, data: TripUpdate, db: Session = Depends(get_db)):
    trip = require_trip(db, trip_id)
    try:
        updated = trip_service.update_trip(db, trip, data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return {**updated.__dict__, "participant_count": len(updated.participants)}


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip_id: int, db: Session = Depends(get_db)):
    trip_service.delete_trip(db, require_trip(db, trip_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{trip_id}/participants", response_model=ParticipantRead, status_code=status.HTTP_201_CREATED)
def create_participant(trip_id: int, data: ParticipantCreate, db: Session = Depends(get_db)):
    trip = require_trip(db, trip_id)
    return trip_service.add_participant(db, trip, data)


@router.delete("/{trip_id}/participants/{participant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_participant(trip_id: int, participant_id: int, db: Session = Depends(get_db)):
    require_trip(db, trip_id)
    participant = trip_service.get_participant(db, trip_id, participant_id)
    if participant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    trip_service.remove_participant(db, participant)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put(
    "/{trip_id}/participants/{participant_id}/preferences",
    response_model=PreferenceRead,
)
def update_preferences(
    trip_id: int, participant_id: int, data: PreferenceWrite, db: Session = Depends(get_db)
):
    require_trip(db, trip_id)
    participant = trip_service.get_participant(db, trip_id, participant_id)
    if participant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    return trip_service.save_preferences(db, participant, data)
