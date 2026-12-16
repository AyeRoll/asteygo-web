import { useCallback, useEffect, useState } from "react";
import { AlertCircle, Menu, X } from "lucide-react";
import { Sidebar, type Page } from "./components/Sidebar";
import { TripDialog } from "./components/TripDialog";
import { Dashboard } from "./features/dashboard/Dashboard";
import { PreferencesPage } from "./features/preferences/PreferencesPage";
import { OptimizationPage } from "./features/optimization/OptimizationPage";
import { TripDetails } from "./features/trips/TripDetails";
import { TripsPage } from "./features/trips/TripsPage";
import { api, type DashboardSummary, type Preference, type Trip, type TripInput } from "./lib/api";

export default function App() {
  const [page, setPage] = useState<Page>("dashboard");
  const [trips, setTrips] = useState<Trip[]>([]);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [selectedTrip, setSelectedTrip] = useState<Trip | null>(null);
  const [editingTrip, setEditingTrip] = useState<Trip | null | undefined>(undefined);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);

  const refresh = useCallback(async () => {
    setError("");
    try {
      const [tripList, dashboard] = await Promise.all([api.trips(), api.dashboard()]);
      setTrips(tripList);
      setSummary(dashboard);
      setSelectedTrip((current) => current ? tripList.find((trip) => trip.id === current.id) ?? null : null);
    } catch (issue) {
      setError(issue instanceof Error ? issue.message : "Could not connect to Asteygo.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);

  function navigate(next: Page) {
    setSelectedTrip(null);
    setPage(next);
    setMenuOpen(false);
  }

  async function saveTrip(input: TripInput) {
    if (editingTrip) {
      await api.updateTrip(editingTrip.id, input);
    } else {
      await api.createTrip(input);
    }
    setEditingTrip(undefined);
    await refresh();
  }

  async function openTrip(id: number) {
    try {
      setSelectedTrip(await api.trip(id));
    } catch (issue) {
      setError(issue instanceof Error ? issue.message : "Could not load trip.");
    }
  }

  async function removeTrip() {
    if (!selectedTrip || !window.confirm(`Delete "${selectedTrip.name}" and its group? This cannot be undone.`)) return;
    try {
      await api.deleteTrip(selectedTrip.id);
      setSelectedTrip(null);
      await refresh();
    } catch (issue) {
      setError(issue instanceof Error ? issue.message : "Could not delete trip.");
    }
  }

  async function addMember(name: string, email: string) {
    if (!selectedTrip) return;
    await api.addParticipant(selectedTrip.id, name, email);
    await refresh();
  }

  async function removeMember(id: number) {
    if (!selectedTrip || !window.confirm("Remove this traveler from the trip?")) return;
    await api.removeParticipant(selectedTrip.id, id);
    await refresh();
  }

  async function savePreferences(id: number, preference: Omit<Preference, "id" | "participant_id">) {
    if (!selectedTrip) return;
    await api.savePreferences(selectedTrip.id, id, preference);
    await refresh();
  }

  return <div className="app-shell">
    <div className={`sidebar-wrap ${menuOpen ? "sidebar-open" : ""}`}><Sidebar onNavigate={navigate} page={page} />{menuOpen && <button aria-label="Close navigation" className="mobile-backdrop" onClick={() => setMenuOpen(false)} />}</div>
    <main className="main-area"><header className="mobile-header"><button aria-label={menuOpen ? "Close menu" : "Open menu"} className="icon-button" onClick={() => setMenuOpen(!menuOpen)}>{menuOpen ? <X size={21} /> : <Menu size={21} />}</button><span className="mobile-brand">asteygo<span>.</span></span><span className="mobile-avatar">Y</span></header>
      {error && <div className="connection-error" role="alert"><AlertCircle size={17} /><span>{error}</span><button onClick={() => void refresh()}>Try again</button></div>}
      {loading ? <div className="loading-state"><span className="loading-mark">✳</span><p>Making space for your plans…</p></div>
        : selectedTrip ? <TripDetails key={selectedTrip.id} onAddMember={addMember} onBack={() => setSelectedTrip(null)} onDelete={() => void removeTrip()} onEdit={() => setEditingTrip(selectedTrip)} onRemoveMember={removeMember} onSavePreferences={savePreferences} trip={selectedTrip} />
          : page === "dashboard" ? <Dashboard onCreate={() => setEditingTrip(null)} onOpen={(trip) => void openTrip(trip.id)} onSeeTrips={() => navigate("trips")} summary={summary} trips={trips} />
            : page === "trips" ? <TripsPage onCreate={() => setEditingTrip(null)} onOpen={(trip) => void openTrip(trip.id)} trips={trips} />
              : page === "preferences" ? <PreferencesPage onOpen={(trip) => void openTrip(trip.id)} trips={trips} />
                : <OptimizationPage trips={trips} />}
    </main>
    {editingTrip !== undefined && <TripDialog key={editingTrip?.id ?? "new-trip"} onClose={() => setEditingTrip(undefined)} onSave={saveTrip} trip={editingTrip} />}
  </div>;
}
