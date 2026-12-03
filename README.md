# Logistics Management System

A full-stack logistics MVP for managing inventory, shipments, waybills and delivery status.

**Stack:** React, TypeScript, Vite, Python standard library, SQLite, Docker, GitHub Actions workflow template.

## Features

- Demo login with salted PBKDF2 password hashes and process-local Bearer tokens.
- Inventory catalogue with stock levels and valuation.
- Waybill creation with atomic stock deduction and over-stock protection.
- Shared shipment records for Orders and Waybills.
- Shipment status flow: `pending` → `shipped` → `delivered`.
- Tracking events, database migration, backup and integrity checks.
- Responsive dashboard, filtering, pagination and shipment detail drawer.

## Architecture

```text
React + TypeScript
        |
        | /api
        v
Python HTTP server  --->  SQLite
                          - users
                          - hubs
                          - items
                          - shipments
                          - shipment_items
                          - tracking_events
```

The frontend uses Vite's `/api` proxy during development. The backend is implemented with Python's standard library and initializes or validates the SQLite schema before listening.

## Quick start

Requirements: Python 3 and Node.js 22.12+.

### Windows

```powershell
.\start.ps1
```

Open http://127.0.0.1:3000 and sign in with `demo` / `demo123`.

### Manual startup

Backend:

```sh
python3 backend/server.py
```

Frontend:

```sh
cd frontend
npm ci
npm run dev
```

### Docker

```sh
docker build -t logistics-system:local .
docker run --rm -p 127.0.0.1:8000:8000 logistics-system:local
```

## Validation

```sh
python3 -m unittest discover -s tests -v
```

```sh
cd frontend
npm test
npm run lint -- --max-warnings=0
npm run build
```

Windows startup tests:

```powershell
py -3 -m unittest discover -s tests/windows -v
```

Latest recorded results: 99 Python tests, 15 frontend tests, 7 Windows startup tests, lint and production build passed.

The CI template is stored at `docs/ci-workflow.yml.disabled`. Move it to `.github/workflows/ci.yml` to enable GitHub Actions.

## Project structure

| Path | Purpose |
| --- | --- |
| `frontend/` | React client, API layer and frontend tests |
| `backend/` | Python HTTP API and authentication |
| `database/` | SQLite schema, migration, backup and verification tools |
| `tests/` | Backend, database and startup tests |
| `docs/` | Architecture, API contract, user stories, wireframes and test evidence |
| `docs/ci-workflow.yml.disabled` | CI template for tests, lint, build and Docker health check |

## Documentation

- [User manual](docs/guides/USER_MANUAL.md)
- [Technical decisions](docs/PROJECT.md)
- [OpenAPI specification](docs/openapi.yaml)
- [Database guide](database/README.md)
- [Test plan](docs/ui/docs/test/test-cases.md)
- [Regression report](docs/ui/docs/test/regression-report-p3.md)

## Scope limitations

This is an MVP, not a production deployment. Registration, role-based authorization, password reset, tracking timeline UI, dispatch, signatures and stock adjustment workflows are not implemented. Demo credentials and process-local tokens are intended for local evaluation only.
