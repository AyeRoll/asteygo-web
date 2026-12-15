export interface Preference {
  id?: number;
  participant_id?: number;
  budget_min: number | null;
  budget_max: number | null;
  available_from: string | null;
  available_to: string | null;
  preferred_destinations: string[];
  activities: string[];
  accommodation: string;
  transportation: string;
  dealbreakers: string[];
}

export interface Participant {
  id: number;
  trip_id: number;
  name: string;
  email: string;
  preferences: Preference | null;
}

export interface Trip {
  id: number;
  name: string;
  destination: string;
  start_date: string;
  end_date: string;
  description: string;
  created_at: string;
  participant_count: number;
  participants: Participant[];
}

export type TripSummary = Pick<
  Trip,
  "id" | "name" | "destination" | "start_date" | "end_date" | "participant_count"
>;

export interface DashboardSummary {
  total_trips: number;
  upcoming_count: number;
  participant_count: number;
  upcoming_trips: TripSummary[];
  recently_created: TripSummary[];
}

export type TripInput = Pick<Trip, "name" | "destination" | "start_date" | "end_date" | "description">;

const apiBase = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}/api/v1${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: string } | null;
    throw new Error(body?.detail ?? `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const api = {
  dashboard: () => request<DashboardSummary>("/dashboard/summary"),
  trips: () => request<Trip[]>("/trips"),
  trip: (id: number) => request<Trip>(`/trips/${id}`),
  createTrip: (input: TripInput) => request<Trip>("/trips", { method: "POST", body: JSON.stringify(input) }),
  updateTrip: (id: number, input: Partial<TripInput>) =>
    request<Trip>(`/trips/${id}`, { method: "PATCH", body: JSON.stringify(input) }),
  deleteTrip: (id: number) => request<void>(`/trips/${id}`, { method: "DELETE" }),
  addParticipant: (tripId: number, name: string, email: string) =>
    request<Participant>(`/trips/${tripId}/participants`, {
      method: "POST", body: JSON.stringify({ name, email }),
    }),
  removeParticipant: (tripId: number, participantId: number) =>
    request<void>(`/trips/${tripId}/participants/${participantId}`, { method: "DELETE" }),
  savePreferences: (tripId: number, participantId: number, preference: Omit<Preference, "id" | "participant_id">) =>
    request<Preference>(`/trips/${tripId}/participants/${participantId}/preferences`, {
      method: "PUT", body: JSON.stringify(preference),
    }),
};
