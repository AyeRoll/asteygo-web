import { ArrowRight, HeartHandshake } from "lucide-react";
import type { Trip } from "../../lib/api";
import { Avatar } from "../../components/Avatar";

export function PreferencesPage({ trips, onOpen }: { trips: Trip[]; onOpen: (trip: Trip) => void }) {
  const members = trips.flatMap((trip) => trip.participants.map((participant, index) => ({ trip, participant, index })));
  const withPreferences = members.filter(({ participant }) => participant.preferences).length;
  return <div className="page-content">
    <section className="welcome-row compact"><div><p className="eyebrow">EVERYONE GETS A SAY</p><h1>What makes a trip <em>yours?</em></h1><p className="welcome-copy">A little about what your crew loves. These details help you plan around each other.</p></div></section>
    <div className="preferences-intro"><span className="preferences-intro-icon"><HeartHandshake size={20} /></span><div><strong>{withPreferences} of {members.length} travelers have shared preferences</strong><p>Preferences live with each trip group. Choose a traveler below to update their profile.</p></div></div>
    {members.length ? <div className="global-members">{members.map(({ trip, participant, index }) => <button className="global-member" key={`${trip.id}-${participant.id}`} onClick={() => onOpen(trip)}><Avatar index={index} name={participant.name} size="small" /><span className="global-member-name"><strong>{participant.name}</strong><small>{trip.name} · {trip.destination}</small></span><span className="global-member-status">{participant.preferences ? "Profile added" : "Add preferences"}</span><ArrowRight size={16} /></button>)}</div> : <div className="empty-state"><span className="empty-asterisk">✳</span><h2>Your group's story starts with an invite.</h2><p>Create a trip and add travelers to start gathering everyone's preferences.</p></div>}
  </div>;
}
