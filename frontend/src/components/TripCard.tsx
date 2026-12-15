import { ArrowUpRight, MapPin, Users } from "lucide-react";
import type { TripSummary } from "../lib/api";
import { formatDateRange } from "../lib/format";

const palettes = ["cover-lisbon", "cover-mountain", "cover-desert", "cover-coast"];

export function TripCard({ trip, index, onOpen }: { trip: TripSummary; index: number; onOpen: () => void }) {
  return (
    <button className="trip-card text-left" onClick={onOpen} type="button">
      <div className={`trip-cover ${palettes[index % palettes.length]}`}>
        <span className="cover-kicker"><MapPin size={13} /> {trip.destination.split(",")[0]}</span>
        <span className="cover-sun" aria-hidden="true" />
        <span className="cover-landscape" aria-hidden="true" />
        <span className="trip-arrow"><ArrowUpRight size={17} /></span>
      </div>
      <div className="trip-card-body">
        <div className="trip-card-title"><h3>{trip.name}</h3><span className="trip-date">{formatDateRange(trip.start_date, trip.end_date)}</span></div>
        <div className="trip-card-meta"><span><MapPin size={14} /> {trip.destination}</span><span><Users size={14} /> {trip.participant_count} {trip.participant_count === 1 ? "traveler" : "travelers"}</span></div>
      </div>
    </button>
  );
}
