from datetime import date, timedelta

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Participant, TravelPreference, Trip


def seed() -> None:
    today = date.today()
    with SessionLocal() as db:
        if db.scalar(select(func.count(Trip.id))):
            return
        trips = [
            Trip(
                name="Coastal reset",
                destination="Lisbon, Portugal",
                start_date=today + timedelta(days=42),
                end_date=today + timedelta(days=48),
                description="A week of tiled streets, long lunches, and ocean air.",
            ),
            Trip(
                name="Mountain weekend",
                destination="Dolomites, Italy",
                start_date=today + timedelta(days=105),
                end_date=today + timedelta(days=110),
                description="Cabin mornings, alpine trails, and a proper offline reset.",
            ),
            Trip(
                name="Desert skies",
                destination="Joshua Tree, California",
                start_date=today - timedelta(days=70),
                end_date=today - timedelta(days=66),
                description="A small-group escape under the wide-open desert sky.",
            ),
        ]
        db.add_all(trips)
        db.flush()
        trip = trips[0]
        members = [
            Participant(name="Maya Chen", email="maya@example.test", trip=trip),
            Participant(name="Theo Brooks", email="theo@example.test", trip=trip),
            Participant(name="Amara Okafor", email="amara@example.test", trip=trip),
        ]
        db.add_all(members)
        db.flush()
        db.add_all([
            TravelPreference(participant_id=members[0].id, budget_min=800, budget_max=1500,
                             preferred_destinations=["Portugal", "Spain"], activities=["food", "coast", "design"],
                             accommodation="Boutique hotel", transportation="Train", dealbreakers=["No overnight flights"]),
            TravelPreference(participant_id=members[1].id, budget_min=600, budget_max=1200,
                             preferred_destinations=["Portugal", "Italy"], activities=["hiking", "food"],
                             accommodation="Apartment", transportation="Public transit", dealbreakers=[]),
        ])
        db.commit()


if __name__ == "__main__":
    seed()
