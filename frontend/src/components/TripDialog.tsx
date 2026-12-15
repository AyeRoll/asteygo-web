import { useEffect, useState, type FormEvent } from "react";
import { X } from "lucide-react";
import type { Trip, TripInput } from "../lib/api";

export function TripDialog({ trip, onClose, onSave }: {
  trip: Trip | null;
  onClose: () => void;
  onSave: (input: TripInput) => Promise<void>;
}) {
  const [form, setForm] = useState<TripInput>({
    name: "", destination: "", start_date: "", end_date: "", description: "",
  });
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (trip) setForm({
      name: trip.name, destination: trip.destination, start_date: trip.start_date,
      end_date: trip.end_date, description: trip.description,
    });
  }, [trip]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSave(form);
    } catch (issue) {
      setError(issue instanceof Error ? issue.message : "Could not save this trip.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="dialog-backdrop" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section aria-labelledby="trip-dialog-title" aria-modal="true" className="dialog" role="dialog">
        <div className="dialog-heading"><div><p className="eyebrow">YOUR NEXT CHAPTER</p><h2 id="trip-dialog-title">{trip ? "Edit your trip" : "Start a new trip"}</h2></div><button aria-label="Close dialog" className="icon-button" onClick={onClose}><X size={19} /></button></div>
        <form className="form-stack" onSubmit={submit}>
          <label>Trip name<input autoFocus maxLength={120} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="A week in the sun" required value={form.name} /></label>
          <label>Destination<input maxLength={120} onChange={(e) => setForm({ ...form, destination: e.target.value })} placeholder="Lisbon, Portugal" required value={form.destination} /></label>
          <div className="form-row"><label>Start date<input onChange={(e) => setForm({ ...form, start_date: e.target.value })} required type="date" value={form.start_date} /></label><label>End date<input min={form.start_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} required type="date" value={form.end_date} /></label></div>
          <label>A little about it <span className="optional">(optional)</span><textarea maxLength={2000} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="What are you dreaming up?" rows={3} value={form.description} /></label>
          {error && <p className="form-error" role="alert">{error}</p>}
          <div className="dialog-actions"><button className="button button-quiet" onClick={onClose} type="button">Cancel</button><button className="button button-primary" disabled={saving} type="submit">{saving ? "Saving…" : trip ? "Save changes" : "Create trip"}</button></div>
        </form>
      </section>
    </div>
  );
}
