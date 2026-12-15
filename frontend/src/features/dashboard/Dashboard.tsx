import { ArrowRight, CalendarDays, Compass, Plus, Users } from "lucide-react";
import type { DashboardSummary, Trip, TripSummary } from "../../lib/api";
import { TripCard } from "../../components/TripCard";

export function Dashboard({ summary, trips, onCreate, onOpen, onSeeTrips }: {
  summary: DashboardSummary | null;
  trips: Trip[];
  onCreate: () => void;
  onOpen: (trip: TripSummary) => void;
  onSeeTrips: () => void;
}) {
  const upcoming = summary?.upcoming_trips ?? [];
  const today = new Intl.DateTimeFormat("en", { weekday: "long", day: "numeric", month: "long" })
    .format(new Date()).toUpperCase();
  return <div className="page-content">
    <section className="welcome-row"><div><p className="eyebrow">{today}</p><h1>Make room for <em>somewhere.</em></h1><p className="welcome-copy">The best trips happen when everyone's in. Let's make it easy.</p></div><button className="button button-primary" onClick={onCreate}><Plus size={17} /> Plan a trip</button></section>
    <section className="hero-panel"><div className="hero-copy"><span className="hero-tag"><span className="live-dot" /> YOUR GROUP, YOUR GETAWAY</span><h2>More yeses.<br /><em>Less figuring it out.</em></h2><p>Bring everyone's ideas together and find a trip that feels right for the whole crew.</p><button className="hero-link" onClick={onCreate}>Start planning <ArrowRight size={16} /></button></div><div className="hero-art" aria-label="Illustration of a sunny Mediterranean coastal landscape" role="img"><span className="hero-sun" /><span className="hero-cloud cloud-one" /><span className="hero-cloud cloud-two" /><span className="hero-hill hill-back" /><span className="hero-hill hill-front" /><span className="hero-sea" /><span className="hero-boat">✦</span><span className="hero-art-caption">somewhere good is out there</span></div></section>
    <section className="stats-row" aria-label="Trip statistics">
      <div className="stat-card"><span className="stat-icon stat-red"><Compass size={18} /></span><span className="stat-label">Trips in the making</span><strong>{summary?.total_trips ?? "—"}</strong><small>all your plans, one place</small></div>
      <div className="stat-card"><span className="stat-icon stat-blue"><CalendarDays size={18} /></span><span className="stat-label">On the horizon</span><strong>{summary?.upcoming_count ?? "—"}</strong><small>adventures still to come</small></div>
      <div className="stat-card"><span className="stat-icon stat-green"><Users size={18} /></span><span className="stat-label">Traveling together</span><strong>{summary?.participant_count ?? "—"}</strong><small>people across your trips</small></div>
    </section>
    <section className="section-block"><div className="section-heading"><div><p className="eyebrow">THE GOOD STUFF AHEAD</p><h2>Coming up</h2></div><button className="text-button" onClick={onSeeTrips}>All trips <ArrowRight size={15} /></button></div>
      {upcoming.length ? <div className="trip-grid">{upcoming.slice(0, 3).map((trip, i) => <TripCard index={i} key={trip.id} onOpen={() => onOpen(trip)} trip={trip} />)}</div> : <div className="empty-inline"><span>✳</span><p>No trips on the calendar yet. Your next story starts here.</p><button className="text-button" onClick={onCreate}>Plan the first one <ArrowRight size={15} /></button></div>}
    </section>
    <section className="section-block recent-trips-block"><div className="section-heading"><div><p className="eyebrow">FRESHLY DREAMED UP</p><h2>Recently created</h2></div><button className="text-button" onClick={onSeeTrips}>All trips <ArrowRight size={15} /></button></div>
      {summary?.recently_created.length ? <div className="trip-grid">{summary.recently_created.map((trip, i) => <TripCard index={i + 1} key={trip.id} onOpen={() => onOpen(trip)} trip={trip} />)}</div> : <div className="empty-inline"><span>✳</span><p>Your newest plans will show up here.</p><button className="text-button" onClick={onCreate}>Create a trip <ArrowRight size={15} /></button></div>}
    </section>
    <section className="recent-row"><div className="recent-copy"><span className="recent-icon">✳</span><div><h3>Small plans become big memories.</h3><p>Start with a place. Bring your people.</p></div></div><button className="button button-outline" onClick={onCreate}>Create a trip <Plus size={16} /></button></section>
    {trips.length > 0 && <span className="sr-only">{trips.length} trips in your space</span>}
  </div>;
}
