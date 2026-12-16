import { describe, expect, it } from "vitest";
import type { Trip } from "../../lib/api";
import { buildProblem } from "./OptimizationPage";

const trip: Trip = {
  id: 1,
  name: "Coastal reset",
  destination: "Lisbon",
  start_date: "2027-06-01",
  end_date: "2027-06-07",
  description: "",
  created_at: "2026-12-01T10:00:00Z",
  participant_count: 1,
  participants: [{
    id: 7,
    trip_id: 1,
    name: "Maya Chen",
    email: "maya@example.test",
    preferences: {
      id: 3,
      participant_id: 7,
      budget_min: 600,
      budget_max: 1400,
      available_from: "2027-01-01",
      available_to: "2027-12-31",
      unavailable_dates: [{ start_date: "2027-04-01", end_date: "2027-04-07" }],
      preferred_destinations: ["Portugal"],
      activities: ["food", "coast"],
      excluded_destinations: ["Italy"],
      required_accommodation_tags: ["quiet"],
      excluded_transport_modes: ["bus"],
      accommodation: "Boutique hotel",
      transportation: "Train",
      dealbreakers: ["No overnight flights"],
    },
  }],
};

describe("buildProblem", () => {
  it("translates saved group preferences into solver hard and soft constraints", () => {
    const problem = buildProblem(
      trip,
      ["lisbon", "dolomites"],
      [{ id: "early", label: "Window A", start_date: "2027-04-01", end_date: "2027-04-07" }],
      {},
    );

    expect(problem.travelers[0]).toMatchObject({
      max_budget: 1400,
      available_from: "2027-01-01",
      available_to: "2027-12-31",
      unavailable_dates: [{ start_date: "2027-04-01", end_date: "2027-04-07" }],
      preferred_destinations: ["lisbon"],
      excluded_destinations: ["dolomites"],
      required_accommodation_tags: ["quiet"],
      preferred_accommodation_tags: ["boutique", "hotel"],
      preferred_transport_modes: ["rail"],
      excluded_transport_modes: ["bus"],
    });
    expect(problem.travel_windows).toHaveLength(1);
    expect(problem.accommodations[0].window_costs.early).toBe(problem.accommodations[0].cost_per_traveler);
  });

  it("uses a run-only budget override for a traveler without a saved budget cap", () => {
    const unbudgeted = {
      ...trip,
      participants: [{ ...trip.participants[0], preferences: null }],
    };
    const problem = buildProblem(unbudgeted, ["lisbon"], [], { 7: "850" });
    expect(problem.travelers[0].max_budget).toBe(850);
    expect(problem.travelers[0].preferred_destinations).toEqual([]);
  });
});
