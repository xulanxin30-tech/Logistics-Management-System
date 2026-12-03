# Project Overview and Technical Decisions

This document is the central technical record for the Logistics Management
System. It describes the delivered scope, the architecture, the reasoning
behind the main design decisions and the conventions for proposing and
reviewing changes. See the [README](../README.md) for implementation status
and local run instructions, and [Contributing](guides/CONTRIBUTING.md) for
the development workflow.

## 1. System overview

The system is a working MVP for a small logistics operation: sign in, inspect
warehouse inventory, create a waybill (which deducts stock), and move a
shipment through `pending` → `shipped` → `delivered`. Orders and Waybills are
two views of the same `shipments` records. Registration, a tracking-timeline
UI, dispatch, signatures and a configurable admin dashboard are deliberately
out of scope for this build.

| Layer | Choice | Notes |
| :--- | :--- | :--- |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS | Login, dashboard, inventory, orders and waybill screens; Vite proxies `/api` to the backend. |
| Backend | Python 3 standard library (`http.server`) | JSON endpoints under `/api`; no third-party Python dependencies; Bearer tokens for writes. |
| Data | SQLite (`backend/lms.db`, overridable with `LMS_DB_PATH`) | Schema v1.2: six tables, seven named indexes, one trigger, one view and seed rows. |
| Tooling | `database/db_manager.py`, `start.ps1`, Dockerfile, GitHub Actions | Migration, backup, verification, one-command Windows startup, container build and CI. |

Design and validation details live in the [index plan](index-plan.md), the
[schema freeze and clean-rebuild record](db-freeze-P4.md), the
[database guide](../database/README.md), the [API contract](openapi.yaml),
the [frontend guide](../frontend/README.md) and the
[test documentation](ui/docs/test/test-cases.md).

## 2. Architecture and data flow

The browser calls the Python backend under `/api`. Writes require a Bearer
token obtained from `POST /api/auth/login`; catalogue, shipment and health
reads are public. The backend reads and writes one SQLite file, so the
frontend, the startup script and the tests all observe the same persisted
state. Timestamps are stored in UTC and displayed in the browser's local
time zone. Stock, shipments, tracking events and users survive a backend
restart; tokens are process-local and expire when the process restarts, after
which the frontend clears the session and returns to sign-in.

## 3. Technical decisions

### 3.1 One database for every workflow

Login, inventory, waybill creation and status updates all use the same
Python API and one SQLite database. Orders and Waybills therefore show the
same shipments rather than maintaining two separate lists. Using the
standard library for the server keeps the runtime dependency-free and makes
`python backend/server.py` a complete local setup.

### 3.2 Atomic stock deduction

Creating a waybill inserts the shipment, its shipment item, the initial
tracking event and deducts stock in a single transaction. An over-stock
request returns HTTP 409 with `{ "error": "insufficient inventory" }` and
creates no partial shipment. Changing a shipment's status appends a tracking
event but does not deduct stock again. The delivery confirmation and hub
feeds remain future work; the current three-status flow is not an enforced
state machine.

### 3.3 Authentication and session handling

Passwords are stored as salted PBKDF2-SHA256 hashes. Login reads the `users`
table and returns the public user id, username and role. The startup path
adds a `demo` account only if it is missing, without replacing an existing
password. Other seed accounts have placeholder hashes and cannot sign in.
Tokens are held in process memory, so a restart invalidates existing
sessions while all persisted business data is retained.

### 3.4 Schema versioning, migration and startup protection

`database/schema.sql` defines schema v1.2 (`PRAGMA user_version = 2`). The
backend applies it only to a database with version zero and no user-defined
schema objects. Startup rejects incomplete databases, view-only databases
and unsupported versions before adding the demo account or opening the HTTP
listener, so existing data is never silently rebuilt. `db_manager.py`
supports forward migration in one transaction (with rollback on failure),
backup, rebuild and verification; there is no downgrade command, so a
pre-migration backup is the recovery path. Supported v1.1 and v1.2
databases remain compatible, and duplicate v1.1 order lines are combined
without altering stock.

### 3.5 Indexes, price snapshot and summary view

Seven named indexes support planned reporting and tracking queries. Existing
primary-key and UNIQUE access paths are intentionally not duplicated. A
trigger copies the catalogue `unit_price` onto an order line when the caller
omits the price, so historical orders retain their sale price; CHECK and
UNIQUE guards protect stock, quantity and SKU values at the database level.
The `v_shipment_order_summary` view reports line counts, units and amounts
per order. See the [index plan](index-plan.md) for query plans and
maintenance notes.

### 3.6 API contract and frontend integration

Success responses are raw JSON objects/arrays; errors use `{ "error" }` with
HTTP status codes, including 409 for insufficient stock. The frontend uses
typed request modules with token injection and surfaces backend errors in
the UI. Empty, loading and error states are implemented; inventory shows
only fields stored in the schema. The full endpoint list is documented in
[openapi.yaml](openapi.yaml).

### 3.7 Build, CI and container packaging

GitHub Actions runs the Python suite, frontend lint/test/build, the Windows
startup suite and a Docker image build that checks `/api/health` through the
published port. The image sets `LMS_HOST=0.0.0.0` so the server accepts
requests forwarded to the container. `start.ps1` starts both servers,
verifies the API proxy and cleans up processes on failure. No environment
file is required for local development; `VITE_API_BASE_URL` selects another
backend address and `LMS_DB_PATH` selects another database.

### 3.8 Validation strategy

Automated suites cover the backend API and edge cases, database migration
and schema guards, frontend API workflows against a real temporary Python
server, and Windows startup behaviour. The regression evidence reports
99 Python tests, 15 frontend tests and 7 startup tests passing, with lint
and a production build clean. Manual demo cases exercise sign-in, waybill
creation with stock deduction, status updates and the over-stock guard on a
fresh disposable database, with screenshots and transcript evidence under
`ui/docs/test/evidence/`. These checks establish the delivered workflow,
not coverage of unimplemented modules or a production deployment.

## 4. Delivered scope and exclusions

Delivered: sign-in, inventory view, waybill creation with atomic stock
deduction, shipment status updates, shared Orders/Waybills views, local
search, status filtering and pagination, persistence across restarts,
schema migration/backup tooling, a user manual, release notes, Dockerfile
and CI.

Out of scope: registration and password reset, role-specific pages, a
tracking-timeline UI, dispatch and courier assignment, signature capture,
multi-item waybills, stock-in/out recording, shipment cancellation,
production session management and deployment automation.

## 5. Contribution and review workflow

Use short-lived task branches from an up-to-date `main` and open a pull
request back to `main`. Each PR needs a linked task, a description of the
change and its reason, actual validation results, any documentation impact
and at least one reviewer. Address review comments on the same branch and
request another review when the reviewed content changes. A reviewer checks
acceptance criteria, correctness, integration impact and validation
evidence; CI results are necessary but do not by themselves establish
business coverage. After a design or schema decision is merged, changes stay
possible through the normal PR process — explain the reason and the effect
on scope, interfaces, data and timing, and involve the affected reviewers.

## 6. Change-record templates

The blocks below are templates for recording work and decisions. Keep one
authoritative entry and link to it from the PR; avoid duplicate copies in
issues and documents.

### Task template

```markdown
### TASK-<id>: <short title>

- Contributor / assignee:
- Reviewers / affected areas:
- Expected result:
- Acceptance checks:
- Due date: <date, or not yet agreed>
- Next progress update: <date/time, or not yet agreed>
- Status: <planned / in progress / blocked / in review / done>
- Evidence: <PR, design, test result or document links>
```

Agree unresolved dates before committing to delivery. Mark a task done after
its acceptance checks are satisfied; repository changes also require a
merged PR.

### Progress template

```markdown
### Progress: <task reference>

- Date and contributor:
- Work completed since the previous update, with evidence:
- Blockers and effect on delivery:
- Next step / help needed:
- Due date and next update, including any agreed changes:
```

### Decision template

```markdown
### Decision: <topic>

- Date:
- Decision and reason:
- Source / evidence:
- Affected areas or documents:
- Follow-up and due date:
```

Keep entries brief, factual and linked to evidence. Record only actual
decisions, confirmations and work; keep private concerns out of public
repository records.

## 7. Related documents

- [README](../README.md): implementation status and local run instructions.
- [Contributing](guides/CONTRIBUTING.md): branching, reviews and PR workflow.
- [Contributor guidelines](guides/CODE_OF_CONDUCT.md): collaboration and attribution.
- [Index plan](index-plan.md) and [schema freeze](db-freeze-P4.md): database design and rebuild evidence.
- [Test cases](ui/docs/test/test-cases.md) and [regression report](ui/docs/test/regression-report-p3.md): manual plan and automated results.
