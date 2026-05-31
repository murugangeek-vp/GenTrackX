# REST API Reference Guide

All resources are versioned under `/api/v1` except root observability metrics path.

## Endpoints Checklist

### Authentication (`/api/v1/auth`)
- `POST /register`: Registers new system users.
- `POST /login`: Validates password and generates JWT access tokens.
- `POST /sso`: Redirects login to Keycloak SSO provider mockup.
- `GET /me`: Returns details of active logged-in user session.

### Settings Admin (`/api/v1/admin`)
- `GET /settings`: Returns merged environment values and DB config overrides.
- `POST /settings`: Sets individual config overrides.
- `POST /settings/batch`: Sets bulk provider overrides.

### Project & Delivery (`/api/v1/projects`)
- `POST /organizations`: Creates new tenants.
- `POST /`: Creates projects.
- `GET /`: Lists all projects.
- `POST /{project_id}/sprints`: Adds sprints.
- `POST /{project_id}/stories`: Adds backlog items.
- `POST /{project_id}/upload`: Bulk uploads stories/defects via Excel/CSV spreadsheets.

### Requirements & AI Recommendations (`/api/v1/requirements`)
- `POST /submit`: Ingests requirements, index chunks in RAG Vector DB, and triggers AI architecture recommendations.

### Architecture Board Reviews (`/api/v1/reviews`)
- `POST /seed`: Populates workbook checklist questions.
- `POST /toggle-item/{item_id}`: Checked state and computes score (0-100).
- `POST /submit-review/{checklist_id}`: Finalizes audit review and triggers approval Temporal workflow.

### Support Ops (`/api/v1/support`)
- `POST /incidents`: Logs systems outages.
- `POST /incidents/{incident_id}/rca`: Submits Root Cause Analysis logs.

### AI Copilot Assistant (`/api/v1/copilot`)
- `POST /chat`: RAG augmented conversational assistant with auto-task generation side-effects.

### Observability Metrics
- `GET /metrics`: Serves Prometheus telemetry lines.
