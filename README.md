# aiimi · User Directory
 
A small full-stack user directory: search users by name, view their details as
cards, and add new users — with validation and duplicate rejection.
 
Built for the aiimi technical assessment.
 
- **Frontend:** Vue 3 + TypeScript + SCSS (Vite)
- **Backend:** Python + FastAPI
- **Data:** SQLite, accessed with parameterised SQL via a small repository layer
---
 
## Quick start
 
You'll need **Python 3.11+** and **Node 18+**. Run the backend and frontend in
two terminals.
 
### 1. Backend (port 8000)
 
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
 
The database (`users.db`) is created and seeded with the 12 sample users on
first launch. Interactive API docs are available at http://localhost:8000/docs.
 
### 2. Frontend (port 5173)
 
```bash
cd frontend
npm install
npm run dev
```
 
Open http://localhost:5173. Vite proxies `/api` to the backend on port 8000, so
no CORS configuration is needed in development.
 
---
 
## Project structure
 
```
aiimi-user-directory/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app factory + routes
│   │   ├── models.py        # Pydantic schemas + validators (camelCase API)
│   │   ├── repository.py    # All SQL lives here (parameterised queries)
│   │   ├── database.py      # Connection + schema/index creation
│   │   ├── seed.py          # Seeds the sample users on first run
│   │   ├── config.py        # Settings (DB path, CORS origins)
│   │   └── data/
│   │       └── seed_users.json
│   ├── tests/
│   │   └── test_api.py      # 15 API tests (pytest + TestClient)
│   ├── requirements.txt
│   └── requirements-dev.txt
└── frontend/
    └── src/
        ├── App.vue          # Layout + state orchestration
        ├── api.ts           # Typed fetch client + error parsing
        ├── types.ts         # Shared TS interfaces
        ├── components/
        │   ├── SearchBar.vue    # Debounced search + suggestions dropdown
        │   ├── UserCard.vue     # Result card
        │   ├── NewUserForm.vue  # Create-user form + client validation
        │   └── ToastHost.vue    # Notifications
        ├── composables/
        │   └── useToasts.ts
        └── styles/
            └── main.scss    # Design tokens + reset + transitions
```
 
---
 
## Requirements
 
| Requirement | Status |
| --- | --- |
| UI styled to spec | ✅ |
| Suggestions appear after typing 2 characters | ✅ |
| Matches on first **or** last name | ✅ |
| Selecting a match displays all fields per spec | ✅ |
| User can add to the dataset | ✅ |
| New searches return newly created users | ✅ |
| **Bonus:** phone & email validation | ✅ |
| **Bonus:** duplicates rejected | ✅ |
 
---
 
## API
 
Base path: `/api`
 
| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `GET` | `/users` | List all users |
| `GET` | `/users/search?q=` | Search by partial first/last name (returns `[]` for < 2 chars) |
| `GET` | `/users/{id}` | Fetch one user (404 if not found) |
| `POST` | `/users` | Create a user (`201`; `409` duplicate; `422` invalid) |
 
The API speaks **camelCase** (`firstName`, `jobTitle`, …) while Python stays
snake_case internally — Pydantic handles the translation, so there's no manual
field mapping.
 
---
 
## Testing
 
```bash
cd backend
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```
 
15 tests cover seeding, search (minimum length, first/last-name matching,
case-insensitivity, hyphenated names), fetching all fields, 404s, creation,
duplicate rejection (case-insensitive), and validation of phone/email.
 
---
 
## Design decisions & notes
 
- **SQLite with raw, parameterised SQL.** The brief highlighted Python and SQL,
  so the data access is deliberately explicit: every query is hand-written and
  parameterised (no string interpolation, so no SQL injection) and isolated in
  `repository.py`. For a larger system I'd reach for SQLAlchemy + Alembic to get
  an ORM and migrations; at this scale the repository layer keeps the SQL
  visible and the moving parts few.
- **Validation mirrored on both ends.** The backend is the source of truth
  (Pydantic validators), and the form repeats the same rules client-side for
  instant feedback. Phone validation normalises UK formats (strips spaces,
  accepts `+44`/`0044`) before checking; email uses a pragmatic regex.
- **Duplicates = same email (case-insensitive).** Enforced both at the app layer
  (returns `409`) and by a `UNIQUE` index on `LOWER(email)` in the database, so
  the rule holds even under concurrent writes.
- **Search returns full records.** This keeps selection snappy. A dedicated
  `GET /users/{id}` also exists for good REST hygiene, and the frontend calls it
  on selection so the displayed card always sources its data from one place.
- **A few small touches** beyond the spec: an initials monogram fills the card's
  avatar gutter, cards can be removed on hover, and toasts auto-dismiss. The
  dark background and pink accent follow the provided screenshots.
### If I had more time
 
Pagination/virtualised results for large datasets, a debounced "already exists"
hint on the email field before submit, edit/delete endpoints, and a small set of
frontend component tests (Vitest) to match the backend's coverage.
