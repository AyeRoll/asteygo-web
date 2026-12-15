import { Plus } from "lucide-react";
import type { Trip } from "../../lib/api";
import { TripCard } from "../../components/TripCard";

export function TripsPage({ trips, onCreate, onOpen }: { trips: Trip[]; onCreate: () => void; onOpen: (trip: Trip) => void }) {
  return <div className="page-content">
    <section className="welcome-row compact"><div><p className="eyebrow">ALL YOUR GETAWAYS</p><h1>Your <em>trips.</em></h1><p className="welcome-copy">Every plan, possibility, and place you're dreaming about.</p></div><button className="button button-primary" onClick={onCreate}><Plus size={17} /> Plan a trip</button></section>
    {trips.length ? <div className="trip-grid all-trips-grid">{trips.map((trip, i) => <TripCard index={i} key={trip.id} onOpen={() => onOpen(trip)} trip={trip} />)}</div> : <div className="empty-state"><span className="empty-asterisk">✳</span><h2>Your map is wide open.</h2><p>Give your next getaway a name, pick a place, and bring your people along.</p><button className="button button-primary" onClick={onCreate}><Plus size={17} /> Plan a trip</button></div>}
  </div>;
}
