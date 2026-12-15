# Asteygo

Asteygo is a local-first foundation for group travel planning. This initial version provides a responsive trip dashboard, trip and participant management, persisted travel preferences, and a versioned REST API. It uses synthetic data only and needs no hosted services or credentials.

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
```

To run only one server, use `npm run dev:frontend` or `npm run dev:backend`. Backend commands expect the Python environment above to be active.

## Project structure

```text
backend/
  app/
    api/                 # Versioned REST routers and dependencies
    core/                # Settings and application lifecycle
    db/                  # Engine, session, and ORM base
    engine/              # Database-independent recommendation contracts
    models/              # SQLAlchemy entities
    schemas/             # Pydantic request/response validation
    services/            # Business operations
  alembic/               # Database migrations
  tests/                 # API, service, and engine tests
frontend/
  src/
    components/          # Shared UI
    features/            # Dashboard, trips, and group preferences
    lib/                 # Typed REST client
    pages/               # App screens
```

## API overview

All application endpoints are under `/api/v1`:

- `GET /dashboard/summary` — trip counts, upcoming trips, and recently created trips
- `GET|POST /trips` and `GET|PATCH|DELETE /trips/{trip_id}` — trip lifecycle
- `POST|DELETE /trips/{trip_id}/participants[/{participant_id}]` — group membership
- `PUT /trips/{trip_id}/participants/{participant_id}/preferences` — travel preferences

Interactive API reference: `/docs`. The JSON API is independent of the web client and suitable for future React Native clients.

## Database and migrations

SQLite is the safe default. Set `ASTEYGO_DATABASE_URL` to use another SQLAlchemy-supported local database URL. `ASTEYGO_CORS_ORIGINS` accepts a comma-separated list of allowed origins.

After changing models, create and review a migration from `backend/`:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

To reset the local sample database, stop the app, remove `backend/data/asteygo.db`, then run `npm run dev` again.

## Recommendation engine boundary

The next intelligence work belongs in `backend/app/engine/`. Its typed contracts define hard-constraint evaluation, soft-preference scoring, group compatibility scoring, and destination recommendations. The module has no imports from the API, ORM, or frontend. Implement algorithms there against plain data contracts, with isolated unit tests, before exposing them through a service or endpoint. No recommendations are fabricated in this foundation.

## Architecture notes

- Routers own HTTP concerns; services own trip operations; schemas validate all API input and output.
- Participants belong to a trip and may have one structured preference profile. SQLAlchemy cascade behavior keeps lifecycle operations consistent.
- Migrations are the database schema source of truth; startup runs migrations and seeds only an empty database.
- The frontend talks only to the versioned REST API, including during local development.
