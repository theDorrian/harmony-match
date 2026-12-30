# Harmony

A voluntary, adults-only matchmaking demo for people considering long-term relationships. Each introduction reflects two sets of preferences. Explore values, family plans and everyday choices before deciding whether to start a conversation.

![Harmony landing page](docs/landing.png)

## Run locally

Install Docker Desktop with Compose v2. From the repository root run

```sh
docker compose up --build
```

Wait for Uvicorn startup. On the first run Alembic creates the schema and the Python seed script creates 1,000 fictional adult profiles. Use [the app](http://localhost:3000), [API](http://localhost:8000/openapi.json) and [interactive docs](http://localhost:8000/docs). Use localhost consistently in Chromium for the Secure cookie exception on loopback. Stop with docker compose down. Preserve the database and key volumes together.

### Demo tour

Sign in as **harmony.demo@example.com**. On macOS copy the generated password without printing it with

```sh
docker compose exec -T api cat /keys/DEMO_PASSWORD.key | pbcopy
```

On other systems omit the pipe to display it privately. If you set DEMO_PASSWORD before initialization, use that value instead. The seeded account has aggregate analytics access. Its profile is editable and deletion is permanent.

1. Open Discover and expand the compatibility breakdown. Inspect strengths, differences, discussion prompts and coverage.
2. Express interest in a fictional candidate. Simulated candidates return interest automatically and never send messages. Use two registered accounts in separate browser contexts to try two-way chat if mutually recommended.
3. In Matches, select mutual disclosure to see only approved responses. Refresh to load new messages. Blocking removes the conversation.
4. To explore onboarding, log out and create a fictional 18+ profile. Navigate with Save & next or Save & exit. Resume starts at the first incomplete standard section. Profile controls discovery, export, deletion and optional satisfaction feedback.

|Overview|Discovery|
|---|---|
|![Overview](docs/overview.png)|![Discovery](docs/discovery.png)|

[Mobile screenshot](docs/mobile.png)

## Architecture

```mermaid
flowchart LR
  A[Next.js App Router] -->|Cookie and origin checks| B[FastAPI]
  B --> C[Mutual scoring engine]
  B --> D[Simulation provider]
  B --> E[SQLAlchemy Core]
  E --> F[(PostgreSQL 17)]
  G[Alembic and seed job] --> F
  B --> H[Aggregate analytics]
```

React and TypeScript use Tailwind, a local shadcn-style Radix button, Lucide, Recharts, React Hook Form and Zod. Python 3.12 runs FastAPI, Pydantic, SQLAlchemy 2, Argon2id, cryptography and NumPy. Pandas and scikit-learn are isolated to research experiments. Dependency versions are in frontend/package-lock.json and backend/requirements.txt.

Copy .env.example to .env for optional overrides before the **first** run. Use a URL-safe PostgreSQL password for POSTGRES_PASSWORD. The database default is local development only. Leave FERNET_KEY empty to generate a key in the named keys volume or supply a valid Fernet key. Changing a key without migrating ciphertext loses access. SEED controls the profile generator and defaults to 42. Existing databases are never automatically reseeded.

## API and privacy

GET /state returns the current profile, catalog, private answers and permitted conversations. POST /register, /login and /logout manage sessions. POST /save replaces profile and questionnaire state. POST /discover computes introductions. POST /action handles decisions, chat, reporting and ratings. GET /analytics requires the admin role. GET /export returns personal JSON and POST /delete removes the account. All writes require the localhost web origin and X-Harmony header set to 1. Swagger documents request shapes. Use the web app for authenticated writes.

Identity records are separate from opaque profile IDs. Encrypted questionnaire records stay server-side until individually authorized for disclosure. The profile summary and aggregate compatibility are visible to selected candidates. Read [privacy and limits](docs/privacy.md) before testing.

## Matching

The 80-question bilingual catalog spans 20 sections and ten scoring dimensions. Both parties must pass eligibility, hard requirements, coverage and directional minimums. Each direction averages preference fit by importance within dimensions and then applies category weights. The index is 100 times the geometric mean of the two directional results. A score of 92 represents 92 points of alignment. It carries no implied probability of relationship success.

See [scoring rules](docs/matching_algorithm.md), [architecture](docs/architecture.md), [schema](docs/database_schema.md) and [research protocol](docs/model_card.md).

## Development checks

With Compose running and Python 3.12 and Node 24 installed locally

```sh
cd backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q
cd ../frontend
npm ci
npm run lint
npm run build
npx playwright install chromium
npx playwright test
```

Set CAPTURE=1 for Playwright to refresh screenshots. Backend tests use isolated SQLite databases. The browser journey exercises the PostgreSQL stack. GitHub Actions reproduces these checks with a clean Compose environment.

## Interpretation and limits

All seeded analytics represent demonstration activity. Completion uses standard scored questions. Acceptance counts likes per recommendation. Mutual rate counts current matches per liked recommendation. Eligible pool is the mean after profile-level filters, before individual questionnaire and interaction exclusions. Distribution covers currently stored score rows. Satisfaction needs five ratings.

Use fictional data only. Verification is simulated, messages refresh manually, and reports are stored without a staffed moderation workflow. Discovery scans the pool and the rate limiter runs in one process. There is no external identity integration, predictive relationship model, independent security audit or compliance certification. The [roadmap](docs/roadmap.md) covers safeguards for a future pilot.

MIT licensed. See [LICENSE](LICENSE).
