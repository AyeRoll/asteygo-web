import { useMemo, useState } from "react";
import { ArrowRight, BadgeCheck, CircleAlert, LoaderCircle, Sparkles } from "lucide-react";
import { Avatar } from "../../components/Avatar";
import type {
  OptimizationProblem,
  OptimizationResult,
  Trip,
} from "../../lib/api";
import { api } from "../../lib/api";
import { formatDateRange } from "../../lib/format";

const catalog = [
  { id: "lisbon", name: "Lisbon, Portugal", activities: ["food", "coast", "design"], nightly: 115, transit: 190, stayTags: ["boutique", "central"], modes: ["rail", "direct"] },
  { id: "dolomites", name: "Dolomites, Italy", activities: ["hiking", "food", "nature"], nightly: 135, transit: 230, stayTags: ["cabin", "quiet"], modes: ["rail", "bus"] },
  { id: "kyoto", name: "Kyoto, Japan", activities: ["food", "culture", "design"], nightly: 125, transit: 310, stayTags: ["boutique", "quiet"], modes: ["rail", "direct"] },
  { id: "joshua-tree", name: "Joshua Tree, California", activities: ["nature", "hiking", "stargazing"], nightly: 105, transit: 280, stayTags: ["cabin", "private"], modes: ["car", "direct"] },
];

const windowPresets = [
  { id: "early", label: "Window A", offset: 45 },
  { id: "mid", label: "Window B", offset: 105 },
  { id: "late", label: "Window C", offset: 180 },
];

function dateAfter(days: number): string {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

function addDays(date: string, days: number): string {
  const result = new Date(`${date}T12:00:00Z`);
  result.setUTCDate(result.getUTCDate() + days);
  return result.toISOString().slice(0, 10);
}

function matches(list: string[], id: string, label: string): boolean {
  const target = `${id} ${label}`.toLowerCase();
  return list.some((item) => target.includes(item.trim().toLowerCase()));
}

function normalizedTokens(value: string): string[] {
  return value.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
}

function transportModes(value: string): string[] {
  const normalized = value.toLowerCase();
  return [
    ...(normalized.includes("train") || normalized.includes("rail") ? ["rail"] : []),
    ...(normalized.includes("bus") || normalized.includes("transit") ? ["bus"] : []),
    ...(normalized.includes("car") ? ["car"] : []),
    ...(normalized.includes("flight") || normalized.includes("plane") ? ["direct"] : []),
  ];
}

export function buildProblem(
  trip: Trip,
  selectedDestinations: string[],
  windows: { id: string; label: string; start_date: string; end_date: string }[],
  budgetOverrides: Record<number, string>,
): OptimizationProblem {
  const selectedCatalog = catalog.filter((item) => selectedDestinations.includes(item.id));
  const travelers = trip.participants.map((participant) => {
    const preference = participant.preferences;
    const maxBudget = preference?.budget_max ?? Number(budgetOverrides[participant.id] ?? 0);
    return {
      id: String(participant.id),
      name: participant.name,
      max_budget: maxBudget,
      available_from: preference?.available_from ?? null,
      available_to: preference?.available_to ?? null,
      unavailable_dates: preference?.unavailable_dates ?? [],
      preferred_destinations: selectedCatalog
        .filter((place) => matches(preference?.preferred_destinations ?? [], place.id, place.name))
        .map((place) => place.id),
      excluded_destinations: selectedCatalog
        .filter((place) => matches(preference?.excluded_destinations ?? [], place.id, place.name))
        .map((place) => place.id),
      preferred_activities: preference?.activities ?? [],
      required_accommodation_tags: preference?.required_accommodation_tags.flatMap((tag) => normalizedTokens(tag)) ?? [],
      preferred_accommodation_tags: normalizedTokens(preference?.accommodation ?? ""),
      preferred_transport_modes: transportModes(preference?.transportation ?? ""),
      excluded_transport_modes: preference?.excluded_transport_modes.flatMap((mode) => normalizedTokens(mode)) ?? [],
    };
  });
  const accommodations = selectedCatalog.flatMap((place) => [
    {
      id: `${place.id}-stay-1`,
      destination_id: place.id,
      capacity: Math.max(trip.participants.length, 1),
      cost_per_traveler: place.nightly * 6,
      tags: place.stayTags,
      window_costs: Object.fromEntries(windows.map((window, index) => [window.id, place.nightly * 6 + index * 35])),
    },
    {
      id: `${place.id}-stay-2`,
      destination_id: place.id,
      capacity: Math.max(trip.participants.length, 1),
      cost_per_traveler: Math.round(place.nightly * 4.5),
      tags: ["shared", "central"],
      window_costs: Object.fromEntries(windows.map((window, index) => [window.id, Math.round(place.nightly * 4.5) + index * 20])),
    },
  ]);
  const transportation = selectedCatalog.flatMap((place) => place.modes.map((mode, index) => ({
    id: `${place.id}-${mode}`,
    destination_id: place.id,
    mode,
    capacity: Math.max(trip.participants.length, 1),
    cost_per_traveler: place.transit + index * 35,
    window_costs: Object.fromEntries(windows.map((window, windowIndex) => [window.id, place.transit + index * 35 + windowIndex * 25])),
  })));
  return {
    travelers,
    destinations: selectedCatalog.map(({ id, name, activities }) => ({ id, name, activities })),
    travel_windows: windows.map(({ id, start_date, end_date }) => ({ id, start_date, end_date })),
    accommodations,
    transportation,
    time_limit_seconds: 10,
  };
}

export function OptimizationPage({ trips }: { trips: Trip[] }) {
  const [tripId, setTripId] = useState<number | "">(trips[0]?.id ?? "");
  const [selectedDestinations, setSelectedDestinations] = useState<string[]>(catalog.slice(0, 3).map((item) => item.id));
  const [windows, setWindows] = useState(() => windowPresets.map(({ id, label, offset }) => ({
    id, label, start_date: dateAfter(offset), end_date: dateAfter(offset + 6),
  })));
  const [budgetOverrides, setBudgetOverrides] = useState<Record<number, string>>({});
  const [result, setResult] = useState<OptimizationResult | null>(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const trip = trips.find((item) => item.id === tripId);

  const missingBudgets = useMemo(
    () => trip?.participants.filter((member) => (
      member.preferences?.budget_max == null && (budgetOverrides[member.id] ?? "").trim() === ""
    )) ?? [],
    [budgetOverrides, trip],
  );

  async function runOptimization() {
    if (!trip || !trip.participants.length) {
      setError("Add at least one traveler to this trip before optimizing.");
      return;
    }
    if (!selectedDestinations.length || !windows.length) {
      setError("Choose at least one destination and travel window.");
      return;
    }
    if (missingBudgets.length) {
      setError("Set a maximum budget for every traveler before solving.");
      return;
    }
    setRunning(true);
    setError("");
    setResult(null);
    try {
      const problem = buildProblem(trip, selectedDestinations, windows, budgetOverrides);
      setResult(await api.optimize(problem));
    } catch (issue) {
      setError(issue instanceof Error ? issue.message : "The optimization request failed.");
    } finally {
      setRunning(false);
    }
  }

  function toggleDestination(id: string) {
    setSelectedDestinations((selected) => selected.includes(id)
      ? selected.filter((item) => item !== id)
      : [...selected, id]);
    setResult(null);
  }

  return <div className="page-content optimizer-page">
    <section className="welcome-row compact"><div><p className="eyebrow">THE GROUP TRAVEL SOLVER</p><h1>Find the plan that <em>fits.</em></h1><p className="welcome-copy">Compare shared dates, real constraints, lodging capacity, and travel preferences in one solve.</p></div></section>
    {!trips.length ? <div className="empty-state"><span className="empty-asterisk">✳</span><h2>Start with a group.</h2><p>Create a trip and add travelers before building an optimization scenario.</p></div> : <>
      <section className="optimizer-controls">
        <div className="optimizer-section-head"><div><p className="eyebrow">01 — THE GROUP</p><h2>Who’s coming?</h2></div><select aria-label="Select trip group" onChange={(event) => { setTripId(Number(event.target.value)); setResult(null); }} value={tripId}><option value="" disabled>Select a trip</option>{trips.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></div>
        {trip && !trip.participants.length && <p className="optimizer-hint">Add group members to this trip to start an optimization.</p>}
        {trip?.participants.map((member, index) => <div className="solver-traveler" key={member.id}><Avatar index={index} name={member.name} size="small" /><div className="solver-traveler-name"><strong>{member.name}</strong><small>{member.preferences?.available_from && member.preferences.available_to ? `Available ${formatDateRange(member.preferences.available_from, member.preferences.available_to)}` : "No date limits saved"}</small></div><label className="budget-input"><span>Max budget</span><div><span>$</span><input aria-label={`${member.name} maximum budget`} min="0" onChange={(event) => { setBudgetOverrides({ ...budgetOverrides, [member.id]: event.target.value }); setResult(null); }} placeholder="Required" type="number" value={member.preferences?.budget_max ?? budgetOverrides[member.id] ?? ""} /></div>{member.preferences?.budget_max == null && <small>For this solve only</small>}</label></div>)}
      </section>
      <section className="optimizer-controls">
        <div className="optimizer-section-head"><div><p className="eyebrow">02 — THE POSSIBILITIES</p><h2>Where and when?</h2></div><span className="synthetic-note">Local planning estimates</span></div>
        <p className="optimizer-hint">Choose destinations and compare three flexible date windows. Costs are synthetic estimates, not live travel quotes.</p>
        <p className="optimizer-hint">Hard constraints are saved budget, availability, excluded destinations/modes, required lodging tags, and option capacity. Free-text dealbreaker notes are not interpreted by the solver.</p>
        <div className="destination-options">{catalog.map((place) => <label className={`destination-choice ${selectedDestinations.includes(place.id) ? "selected" : ""}`} key={place.id}><input checked={selectedDestinations.includes(place.id)} onChange={() => toggleDestination(place.id)} type="checkbox" /><span><strong>{place.name}</strong><small>{place.activities.join(" · ")}</small></span><span className="destination-check">{selectedDestinations.includes(place.id) ? "✓" : "+"}</span></label>)}</div>
        <div className="window-options">{windows.map((window, index) => <div className="window-row" key={window.id}><span className="window-label">{String.fromCharCode(65 + index)}</span><label>From<input onChange={(event) => { setWindows(windows.map((item) => item.id === window.id ? { ...item, start_date: event.target.value, end_date: item.end_date < event.target.value ? addDays(event.target.value, 6) : item.end_date } : item)); setResult(null); }} type="date" value={window.start_date} /></label><label>To<input min={window.start_date} onChange={(event) => { setWindows(windows.map((item) => item.id === window.id ? { ...item, end_date: event.target.value } : item)); setResult(null); }} type="date" value={window.end_date} /></label><span className="window-duration">7 days</span></div>)}</div>
      </section>
      <button className="button button-primary optimize-button" disabled={running || !trip?.participants.length || !selectedDestinations.length} onClick={() => void runOptimization()}>{running ? <><LoaderCircle className="spin" size={17} /> Solving the group plan…</> : <><Sparkles size={17} /> Find the best feasible plan</>}</button>
      {error && <div className="solver-error" role="alert"><CircleAlert size={18} /><span>{error}</span></div>}
      {result && <OptimizationResultPanel result={result} />}
    </>}
  </div>;
}

function OptimizationResultPanel({ result }: { result: OptimizationResult }) {
  const isFeasible = result.status === "OPTIMAL" || result.status === "FEASIBLE";
  return <section aria-live="polite" className={`solver-result ${isFeasible ? "result-feasible" : "result-infeasible"}`}>
    <div className="result-heading"><div className="result-status-icon">{isFeasible ? <BadgeCheck size={22} /> : <CircleAlert size={22} />}</div><div><p className="eyebrow">SOLVER RESULT · {result.solve_time_ms} MS</p><h2>{isFeasible ? result.destination_name : result.status === "INFEASIBLE" ? "No feasible itinerary" : "No solution found yet"}</h2></div><span className="proof-pill">{result.status === "OPTIMAL" ? "OPTIMALITY PROVEN" : result.status}</span></div>
    {isFeasible ? <>
      <div className="result-facts"><div><span>Travel window</span><strong>{result.start_date && result.end_date ? formatDateRange(result.start_date, result.end_date) : "—"}</strong></div><div><span>Estimated group total</span><strong>${result.total_estimated_cost?.toLocaleString()}</strong></div><div><span>Group preference points</span><strong>{result.total_satisfaction_score} / {result.traveler_plans.length * 100}</strong></div><div><span>Optimality gap</span><strong>{result.optimality_gap_percent?.toFixed(2)}%</strong></div></div>
      <div className="result-assignments">{result.traveler_plans.map((plan, index) => <div className="result-assignment" key={plan.traveler_id}><Avatar index={index} name={plan.traveler_name} size="small" /><div><strong>{plan.traveler_name}</strong><small>{plan.accommodation_id.replace(/-/g, " ")} · {plan.transportation_id.replace(/-/g, " ")}</small></div><span>{plan.satisfaction_score} pts</span><b>${plan.estimated_cost}</b></div>)}</div>
    </> : <p className="infeasible-copy">{result.explanation[0]}</p>}
    <div className="result-explanation">{result.explanation.map((line) => <p key={line}><ArrowRight size={14} />{line}</p>)}</div>
  </section>;
}
