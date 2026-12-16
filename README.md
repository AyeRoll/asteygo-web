# Asteygo

Asteygo is a local-first group travel optimization system. The web app manages trips, groups, and traveler preferences; a CP-SAT solver searches for a feasible shared destination/date window and per-traveler accommodation and transportation assignment. It uses SQLite and synthetic planning data only, with no hosted services or credentials.

## Requirements

- Node.js 22.12+ and npm
- Python 3.11+

## Run locally

```bash
npm install
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
npm run dev
```

The first development start applies the SQLite migration and inserts sample trips and participants. The frontend is at [http://localhost:5173](http://localhost:5173); the API and interactive Swagger documentation are at [http://localhost:8000](http://localhost:8000/docs). The database is created at `backend/data/asteygo.db`.

The Vite development server proxies `/api` requests to FastAPI. For separate production deployments, configure `VITE_API_BASE_URL` for the frontend and `ASTEYGO_CORS_ORIGINS` for the API.

## Useful commands

```bash
npm run dev                 # Start frontend and backend
npm run build               # Type-check and build frontend
npm run test                # Frontend unit tests
npm run test:backend        # Backend unit and API tests
npm run benchmark           # Reproducible multi-size solver benchmark
```

To run only one server, use `npm run dev:frontend` or `npm run dev:backend`. Backend commands expect the Python environment above to be active.

## Project structure

```text
backend/
  app/
    api/                 # Versioned REST routers and dependencies
    core/                # Settings and application lifecycle
    db/                  # Engine, session, and ORM base
    engine/              # Database-independent CP-SAT solver and benchmark
    models/              # SQLAlchemy entities
    schemas/             # Pydantic request/response validation
    services/            # Business operations
  alembic/               # Database migrations
  tests/                 # API, service, and engine tests
frontend/
  src/
    components/          # Shared UI
    features/            # Dashboard, trips, preferences, and optimization
    lib/                 # Typed REST client
```

## API overview

All application endpoints are under `/api/v1`:

- `GET /dashboard/summary` — trip counts, upcoming trips, and recently created trips
- `GET|POST /trips` and `GET|PATCH|DELETE /trips/{trip_id}` — trip lifecycle
- `POST|DELETE /trips/{trip_id}/participants[/{participant_id}]` — group membership
- `PUT /trips/{trip_id}/participants/{participant_id}/preferences` — travel preferences
- `POST /optimization/solve` — optimize a submitted group/destination/date/options problem

The optimization request contains travelers and their hard/soft preferences, destinations and activities, date windows, and capacity-limited accommodation and transport options. Option prices can vary by window. The result includes `OPTIMAL`, `FEASIBLE`, `INFEASIBLE`, or `UNKNOWN`, the selected assignments, estimated group cost, preference score, objective, best bound, relative optimality gap, solve time, and human-readable reasoning. `OPTIMAL` means CP-SAT proved global optimality over the submitted options; `INFEASIBLE` means no assignment satisfies the hard constraints.

The objective is `1,000 × total preference points − estimated dollars`. Each traveler can gain up to 100 preference points from destination, activity, accommodation, and transportation matches. Budgets, available date bounds, unavailable date ranges, exclusions, required accommodation tags, and option capacities are hard constraints. Inputs are capped to 100,000 potential assignments and a 30-second solver limit. Costs are estimates supplied with the scenario, not live quotes.

Interactive API reference: `/docs`. The JSON API is independent of the web client and suitable for future React Native clients.

## Database and migrations

SQLite is the safe default. Set `ASTEYGO_DATABASE_URL` to use another SQLAlchemy-supported local database URL. `ASTEYGO_CORS_ORIGINS` accepts a comma-separated list of allowed origins.

After changing models, create and review a migration from `backend/`:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

To reset the local sample database, stop the app, remove `backend/data/asteygo.db`, then run `npm run dev` again.

## Optimization engine and measurable validation

The optimizer lives in `backend/app/engine/` and depends only on plain immutable contracts and OR-Tools CP-SAT—not the API, ORM, or frontend. API schemas translate validated requests into those contracts. This keeps the optimization model independently testable and makes the versioned API reusable from a future React Native client.

The solver tests compare CP-SAT with exhaustive enumeration on a small instance, verify hard-constraint infeasibility and capacity behavior, and test that date-specific price differences change the selected window. Run `npm run benchmark` for 10×15×6 and 20×30×12 synthetic scenarios. The local planning screen is available from **Optimize a trip**. It uses saved participant constraints and a small editable candidate/date set with clearly labelled synthetic costs; incomplete budget caps can be entered as run-only limits. Free-text dealbreaker notes are intentionally not interpreted as machine constraints.

The latest isolated local run included 3,600 potential assignments (10×15×6), proven `OPTIMAL` in 3,189 ms, and 28,800 assignments (20×30×12), returning `FEASIBLE` with an 8.58% relative gap in 10,524 ms including model construction. Runtime and proof status are machine-dependent; rerun the benchmark on the target environment.

The benchmark currently models shared destination/date selection with per-traveler lodging and transport assignments and capacities. Later optimization work can add richer multi-room inventory, trip-duration decisions, and explicit diagnostics for infeasible constraint subsets without coupling those algorithms to persistence.

## Architecture notes

- Routers own HTTP concerns; services own trip operations; schemas validate all API input and output.
- Participants belong to a trip and may have one structured preference profile. SQLAlchemy cascade behavior keeps lifecycle operations consistent.
- Migrations are the database schema source of truth; startup runs migrations and seeds only an empty database.
- The frontend talks only to the versioned REST API, including during local development.
