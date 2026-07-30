# Architecture

The platform is organized as a tenant-aware monorepo. The React portal is a feature-oriented SPA and communicates only with versioned FastAPI endpoints. Tenant identity is carried in the authenticated request context (represented by `X-Tenant-ID` in local development); repositories must always scope reads and writes by this identity.

```mermaid
flowchart LR
  U[Enterprise user] --> P[React portal]
  P --> A[FastAPI API]
  A --> I[Identity provider / Keycloak]
  A --> DB[(PostgreSQL)]
  A --> Q[Redis + RabbitMQ]
  Q --> W[Celery workers]
  W --> M[Model providers / KServe]
```
