import { useEffect, useState, type FormEvent } from "react";
import { ArrowLeft, CalendarDays, MapPin, Plus, Trash2, Users } from "lucide-react";
import type { Participant, Preference, Trip } from "../../lib/api";
import { formatDateRange } from "../../lib/format";
import { Avatar } from "../../components/Avatar";

const emptyPreference = (): Omit<Preference, "id" | "participant_id"> => ({
  budget_min: null, budget_max: null, available_from: null, available_to: null,
  unavailable_dates: [], preferred_destinations: [], activities: [], excluded_destinations: [],
  required_accommodation_tags: [], excluded_transport_modes: [],
  accommodation: "", transportation: "", dealbreakers: [],
});

export function TripDetails({ trip, onBack, onEdit, onDelete, onAddMember, onRemoveMember, onSavePreferences }: {
  trip: Trip;
  onBack: () => void;
  onEdit: () => void;
  onDelete: () => void;
  onAddMember: (name: string, email: string) => Promise<void>;
  onRemoveMember: (id: number) => Promise<void>;
  onSavePreferences: (id: number, preference: Omit<Preference, "id" | "participant_id">) => Promise<void>;
}) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [memberError, setMemberError] = useState("");
  const [editingPreference, setEditingPreference] = useState<number | null>(null);

  return <div className="page-content detail-page">
    <button className="back-link" onClick={onBack}><ArrowLeft size={16} /> All trips</button>
    <div className="detail-hero"><div className="detail-hero-copy"><p className="eyebrow">A TRIP FOR YOUR PEOPLE</p><h1>{trip.name}</h1><div className="detail-meta"><span><MapPin size={16} />{trip.destination}</span><span><CalendarDays size={16} />{formatDateRange(trip.start_date, trip.end_date)}</span></div><p className="detail-description">{trip.description || "A little getaway is taking shape. Add your people and start dreaming together."}</p><div className="detail-actions"><button className="button button-primary" onClick={onEdit}>Edit trip</button><button className="button button-quiet" onClick={onDelete}>Delete trip</button></div></div><div className="detail-illustration"><span className="detail-sun" /><span className="detail-hill one" /><span className="detail-hill two" /><span className="detail-path" /><span className="detail-illustration-label">your next story</span></div></div>
    <div className="members-heading"><div><p className="eyebrow">THE TRAVELING PARTY</p><h2>Your people <span className="member-count">{trip.participants.length}</span></h2></div></div>
    <div className="member-layout"><section className="member-list">{trip.participants.map((member, index) => <MemberCard key={member.id} member={member} index={index} isEditing={editingPreference === member.id} onEdit={() => setEditingPreference(editingPreference === member.id ? null : member.id)} onSave={async (preference) => { await onSavePreferences(member.id, preference); setEditingPreference(null); }} onRemove={() => onRemoveMember(member.id)} />)}
      {!trip.participants.length && <div className="members-empty"><Users size={23} /><p>Your group is a blank canvas. Invite someone to start making plans together.</p></div>}
    </section><form className="invite-card" onSubmit={async (event: FormEvent) => { event.preventDefault(); setMemberError(""); try { await onAddMember(name, email); setName(""); setEmail(""); } catch (err) { setMemberError(err instanceof Error ? err.message : "Could not add participant."); } }}><span className="invite-mark">+</span><h3>Bring your people</h3><p>Good trips are better shared. Add someone to the group.</p><label>Name<input onChange={(e) => setName(e.target.value)} placeholder="Their name" required value={name} /></label><label>Email <span className="optional">(optional)</span><input onChange={(e) => setEmail(e.target.value)} placeholder="name@example.com" type="email" value={email} /></label>{memberError && <p className="form-error" role="alert">{memberError}</p>}<button className="button button-primary full-button" type="submit"><Plus size={16} /> Add to the group</button></form></div>
  </div>;
}

function MemberCard({ member, index, isEditing, onEdit, onSave, onRemove }: {
  member: Participant; index: number; isEditing: boolean; onEdit: () => void;
  onSave: (preference: Omit<Preference, "id" | "participant_id">) => Promise<void>; onRemove: () => void;
}) {
  const [budgetMin, setBudgetMin] = useState("");
  const [budgetMax, setBudgetMax] = useState("");
  const [availableFrom, setAvailableFrom] = useState("");
  const [availableTo, setAvailableTo] = useState("");
  const [unavailableDates, setUnavailableDates] = useState<{ start_date: string; end_date: string }[]>([]);
  const [destinations, setDestinations] = useState("");
  const [activities, setActivities] = useState("");
  const [excludedDestinations, setExcludedDestinations] = useState("");
  const [requiredAccommodationTags, setRequiredAccommodationTags] = useState("");
  const [excludedTransportModes, setExcludedTransportModes] = useState("");
  const [accommodation, setAccommodation] = useState("");
  const [transportation, setTransportation] = useState("");
  const [dealbreakers, setDealbreakers] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  useEffect(() => {
    const preference = member.preferences;
    setBudgetMin(preference?.budget_min?.toString() ?? "");
    setBudgetMax(preference?.budget_max?.toString() ?? "");
    setAvailableFrom(preference?.available_from ?? "");
    setAvailableTo(preference?.available_to ?? "");
    setUnavailableDates(preference?.unavailable_dates ?? []);
    setDestinations(preference?.preferred_destinations.join(", ") ?? "");
    setActivities(preference?.activities.join(", ") ?? "");
    setExcludedDestinations(preference?.excluded_destinations.join(", ") ?? "");
    setRequiredAccommodationTags(preference?.required_accommodation_tags.join(", ") ?? "");
    setExcludedTransportModes(preference?.excluded_transport_modes.join(", ") ?? "");
    setAccommodation(preference?.accommodation ?? "");
    setTransportation(preference?.transportation ?? "");
    setDealbreakers(preference?.dealbreakers.join(", ") ?? "");
  }, [member.preferences]);
  const preference = member.preferences;
  return <article className="member-card"><div className="member-top"><Avatar index={index} name={member.name} /><div className="member-name"><h3>{member.name}</h3><p>{member.email || "Traveler"}</p></div><button aria-label={`Remove ${member.name}`} className="icon-button remove-member" onClick={onRemove}><Trash2 size={16} /></button></div>
    {!isEditing && <div className="preference-summary">{preference ? <><div className="pref-line"><span>Budget</span><strong>{preference.budget_min === null && preference.budget_max === null ? "Not set" : `$${preference.budget_min ?? 0} – $${preference.budget_max ?? "∞"}`}</strong></div><div className="pref-line"><span>Likes</span><strong>{preference.activities.length ? preference.activities.slice(0, 3).join(", ") : "Add activities"}</strong></div><div className="pref-tags">{preference.preferred_destinations.slice(0, 3).map((place) => <span key={place}>{place}</span>)}</div></> : <p className="no-preferences">No preferences yet. Add the things that make a trip feel right.</p>}<button className="text-button preference-edit" onClick={onEdit}>{preference ? "Update preferences" : "Add preferences"} <span>↗</span></button></div>}
    {isEditing && <form className="preferences-form" onSubmit={async (event) => { event.preventDefault(); setError(""); setSaving(true); try { await onSave({ ...emptyPreference(), budget_min: budgetMin ? Number(budgetMin) : null, budget_max: budgetMax ? Number(budgetMax) : null, available_from: availableFrom || null, available_to: availableTo || null, unavailable_dates: unavailableDates.filter((range) => range.start_date && range.end_date), preferred_destinations: destinations.split(",").map((x) => x.trim()).filter(Boolean), activities: activities.split(",").map((x) => x.trim()).filter(Boolean), excluded_destinations: excludedDestinations.split(",").map((x) => x.trim()).filter(Boolean), required_accommodation_tags: requiredAccommodationTags.split(",").map((x) => x.trim()).filter(Boolean), excluded_transport_modes: excludedTransportModes.split(",").map((x) => x.trim()).filter(Boolean), accommodation, transportation, dealbreakers: dealbreakers.split(",").map((x) => x.trim()).filter(Boolean) }); } catch (err) { setError(err instanceof Error ? err.message : "Could not save preferences."); } finally { setSaving(false); } }}><div className="budget-fields"><label>Budget min<input min="0" onChange={(e) => setBudgetMin(e.target.value)} placeholder="$" type="number" value={budgetMin} /></label><label>Budget max<input min="0" onChange={(e) => setBudgetMax(e.target.value)} placeholder="$" type="number" value={budgetMax} /></label></div><div className="budget-fields"><label>Available from<input onChange={(e) => setAvailableFrom(e.target.value)} type="date" value={availableFrom} /></label><label>Available to<input min={availableFrom || undefined} onChange={(e) => setAvailableTo(e.target.value)} type="date" value={availableTo} /></label></div><div className="unavailable-editor"><span>Unavailable dates</span>{unavailableDates.map((range, index) => <div className="budget-fields" key={`unavailable-${index}`}><label>From<input aria-label={`Unavailable range ${index + 1} start`} onChange={(event) => setUnavailableDates(unavailableDates.map((item, i) => i === index ? { ...item, start_date: event.target.value, end_date: item.end_date < event.target.value ? event.target.value : item.end_date } : item))} type="date" value={range.start_date} /></label><label>To<input aria-label={`Unavailable range ${index + 1} end`} min={range.start_date || undefined} onChange={(event) => setUnavailableDates(unavailableDates.map((item, i) => i === index ? { ...item, end_date: event.target.value } : item))} type="date" value={range.end_date} /></label><button aria-label={`Remove unavailable date range ${index + 1}`} className="text-button" onClick={() => setUnavailableDates(unavailableDates.filter((_, i) => i !== index))} type="button">Remove</button></div>)}<button className="text-button" onClick={() => setUnavailableDates([...unavailableDates, { start_date: "", end_date: "" }])} type="button">+ Add unavailable dates</button></div><label>Preferred destinations<input onChange={(e) => setDestinations(e.target.value)} placeholder="Portugal, Japan" value={destinations} /></label><label>Activities<input onChange={(e) => setActivities(e.target.value)} placeholder="Food, hiking, museums" value={activities} /></label><label>Exclude destinations<input onChange={(e) => setExcludedDestinations(e.target.value)} placeholder="Places you won't travel to" value={excludedDestinations} /></label><label>Required accommodation tags<input onChange={(e) => setRequiredAccommodationTags(e.target.value)} placeholder="Tags such as quiet, central, cabin" value={requiredAccommodationTags} /></label><label>Excluded transport modes<input onChange={(e) => setExcludedTransportModes(e.target.value)} placeholder="rail, bus, car, direct" value={excludedTransportModes} /></label><div className="budget-fields"><label>Accommodation preference<input onChange={(e) => setAccommodation(e.target.value)} placeholder="Boutique hotel" value={accommodation} /></label><label>Transportation preference<input onChange={(e) => setTransportation(e.target.value)} placeholder="Train" value={transportation} /></label></div><label>Other dealbreakers (notes)<input onChange={(e) => setDealbreakers(e.target.value)} placeholder="Other constraints to discuss" value={dealbreakers} /></label>{error && <p className="form-error" role="alert">{error}</p>}<div className="preference-actions"><button className="text-button" onClick={onEdit} type="button">Cancel</button><button className="button button-primary small-button" disabled={saving} type="submit">{saving ? "Saving…" : "Save preferences"}</button></div></form>}
  </article>;
}
