export interface Preference {
  id?: number;
  participant_id?: number;
  budget_min: number | null;
  budget_max: number | null;
  available_from: string | null;
  available_to: string | null;
  unavailable_dates: { start_date: string; end_date: string }[];
  preferred_destinations: string[];
  activities: string[];
  excluded_destinations: string[];
  required_accommodation_tags: string[];
  excluded_transport_modes: string[];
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

export interface OptimizationTraveler {
  id: string;
  name: string;
  max_budget: number;
  available_from: string | null;
  available_to: string | null;
  preferred_destinations: string[];
  excluded_destinations: string[];
  preferred_activities: string[];
  required_accommodation_tags: string[];
  preferred_accommodation_tags: string[];
  preferred_transport_modes: string[];
  excluded_transport_modes: string[];
}

export interface OptimizationProblem {
  travelers: OptimizationTraveler[];
  destinations: { id: string; name: string; activities: string[] }[];
  travel_windows: { id: string; start_date: string; end_date: string }[];
  accommodations: {
    id: string;
    destination_id: string;
    capacity: number;
    cost_per_traveler: number;
    tags: string[];
    window_costs: Record<string, number>;
  }[];
  transportation: {
    id: string;
    destination_id: string;
    mode: string;
    capacity: number;
    cost_per_traveler: number;
    window_costs: Record<string, number>;
  }[];
  time_limit_seconds: number;
}

export interface OptimizationResult {
  status: "OPTIMAL" | "FEASIBLE" | "INFEASIBLE" | "UNKNOWN";
  destination_id: string | null;
  destination_name: string | null;
  travel_window_id: string | null;
  start_date: string | null;
  end_date: string | null;
  traveler_plans: {
    traveler_id: string;
    traveler_name: string;
    accommodation_id: string;
    transportation_id: string;
    estimated_cost: number;
    satisfaction_score: number;
    explanation: string[];
  }[];
  total_estimated_cost: number | null;
  total_satisfaction_score: number | null;
  objective_value: number | null;
  best_objective_bound: number | null;
  optimality_gap_percent: number | null;
  solve_time_ms: number;
  explanation: string[];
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
  optimize: (problem: OptimizationProblem) =>
    request<OptimizationResult>("/optimization/solve", { method: "POST", body: JSON.stringify(problem) }),
};
