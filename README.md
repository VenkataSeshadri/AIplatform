# AI Platform

Enterprise AI-platform monorepo with a React 19/MUI web portal and a tenant-aware FastAPI service. The currently implemented vertical slice provides an overview dashboard, projects, an AI Playground, health checks, tenant-scoped project APIs, and generated OpenAPI documentation.

## Repository layout

```text
AIplatform/
├── frontend/                 # React 19 + Vite + TypeScript + Material UI
├── backend/                  # FastAPI application and API tests
├── docs/                     # Architecture documentation
├── docker-compose.yml        # Optional local PostgreSQL and Redis services
└── README.md
```

## Prerequisites

- Node.js 20 or newer (Node 22 LTS recommended)
- npm 10 or newer
- [uv](https://docs.astral.sh/uv/) for the Python environment
- Docker Desktop (optional; required only for the local PostgreSQL and Redis containers)

Verify your installation:

```bash
node --version
npm --version
uv --version
docker --version
```

## Quick start

Open two terminals in the repository root.

### 1. Start the API

```bash
cd backend
uv sync --group dev
uv run uvicorn app.main:app --reload --port 8000
```

The service starts at [http://localhost:8000](http://localhost:8000).

- Health check: [http://localhost:8000/health](http://localhost:8000/health)
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- OpenAPI schema: [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

### 2. Start the portal

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite (normally [http://localhost:5173](http://localhost:5173)). Vite proxies `/api` requests to the FastAPI service at port `8000`.

### Windows PowerShell note

If PowerShell blocks `npm.ps1`, run the command via its executable shim:

```powershell
npm.cmd install
npm.cmd run dev
```

## Run with local infrastructure (optional)

PostgreSQL and Redis are not required for the currently implemented in-memory development API, but the compose file starts them for future persistence, queues, and workers.

```bash
docker compose up -d
docker compose ps
docker compose down
```

Local service ports:

| Service | Address | Credentials |
| --- | --- | --- |
| PostgreSQL | `localhost:5432` | database/user/password: `aiplatform` |
| Redis | `localhost:6379` | none |

## Tests and production build

Run API tests:

```bash
cd backend
uv run pytest -q
```

Build the frontend:

```bash
cd frontend
npm run build
```

The production frontend output is written to `frontend/dist/`.

## API usage

All tenant-scoped endpoints require an `X-Tenant-ID` header containing a UUID. In a production deployment this identity must be derived from a validated authentication token; the header is a local-development mechanism.

Create a project:

```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: 00000000-0000-4000-8000-000000000001" \
  -d '{"name":"Knowledge assistant","description":"Tenant-secure RAG assistant"}'
```

List a tenant's projects:

```bash
curl http://localhost:8000/api/v1/projects \
  -H "X-Tenant-ID: 00000000-0000-4000-8000-000000000001"
```

Run a Playground completion:

```bash
curl -X POST http://localhost:8000/api/v1/playground/completions \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: 00000000-0000-4000-8000-000000000001" \
  -d '{"model":"gpt-4o-mini","prompt":"Create a governed AI rollout plan."}'
```

## Troubleshooting

- **The portal cannot call the API:** confirm the API is running on port `8000`, then start Vite from the `frontend` folder so its proxy configuration is applied.
- **`npm` is blocked in PowerShell:** use `npm.cmd`, as shown above.
- **`uv sync` fails downloading Python:** install Python 3.12+ manually, or fix your organization’s TLS/certificate trust configuration before running `uv sync`.
- **Port already in use:** change the API port in the uvicorn command and update the `/api` proxy target in `frontend/vite.config.ts`.

## Architecture

See [docs/architecture.md](docs/architecture.md) for the current component diagram and tenant-boundary design.

## Roadmap

1. Keycloak OIDC authentication, persisted PostgreSQL repositories, and migrations
2. Organizations, RBAC, audit logs, secret management, and notifications
3. Datasets, model catalog, Prompt Studio, RAG, agents, workflows, and evaluation
4. GPU workloads, model serving, cost, observability, marketplace, and billing
5. Helm, Terraform, OpenShift, GitHub Actions, and enterprise security hardening
