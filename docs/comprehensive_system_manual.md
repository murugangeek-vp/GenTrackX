# Comprehensive System Manual: EAARW Platform

This manual details the step-by-step processes, flows, database relations, and sample payloads for the **Enterprise Agentic AI Architecture Review Workbook (EAARW)**.

---

## 1. Backend Lifecycle & Step-by-Step Request Flow

When an HTTP request enters the FastAPI server, it undergoes a structured pipeline containing verification, authentication, routing, dynamic service resolution, database transactions, and telemetry collection.

### Step-by-Step Backend Request Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor User as Client UI / API Caller
    participant Router as API Gateway / Router
    participant Auth as Security Middleware (JWT/SSO)
    participant Res as Dynamic Service Resolver
    participant DB as SQLite/PostgreSQL Database
    participant Ext as Cloud Provider (AWS/MinIO/LLM)

    User->>Router: HTTP Request (e.g. POST /api/v1/requirements/submit)
    Router->>Auth: Validate JWT Token (Authorization: Bearer <JWT>)
    alt Token is invalid or expired
        Auth-->>User: HTTP 401 Unauthorized
    else Token is valid
        Auth-->>Router: Inject Current User Entity & Role (RBAC Check)
    end
    Router->>Res: Resolve Active Provider (Settings Table check)
    Res->>DB: Fetch Active Provider Name (e.g. LLM_PROVIDER = "openai")
    DB-->>Res: Return setting record
    Res->>Ext: Construct Provider Client Instance (with retrieved API Key)
    Router->>Router: Execute Endpoint Controller Logic
    Router->>DB: Perform SQL Transactions (e.g. insert requirement metadata)
    Router->>Ext: Invoke API call (e.g. OpenAI GPT-4 completion / FAISS indexing)
    Ext-->>Router: Return completion results
    Router->>DB: Commit database state changes
    Router-->>User: HTTP 200 OK Response (with JSON Payload)
```

### Steps in the Pipeline:
1. **HTTP Request Ingress**: The client initiates an API call (e.g., submitting project requirements or logging an incident).
2. **CORS & Middleware Checks**: FastAPI handles CORS headers allowing connections across domains.
3. **Authentication & RBAC Inspection**:
   - The `OAuth2PasswordBearer` dependency extracts the JWT from the header.
   - It decodes the token using the system key (`JWT_SECRET`) and checks the expiration (`exp`) and claims (`sub`).
   - The `RoleChecker` verifies if the user's role matches the required permission parameters for that endpoint (e.g. only Admins can execute settings updates).
4. **Dynamic Provider Resolution**:
   - The database is scanned for override settings stored in the `settings` table.
   - The corresponding client resolver (LLM, Storage, or Vector) instantiates the active provider (e.g., switching from Local FAISS to Pinecone, or MinIO to AWS S3) at runtime without requiring a server reboot.
5. **Execution of Controller Business Logic**: The CQRS command or query executes. If a file upload is processed, the data is parsed via the OpenPyXL parser.
6. **AI RAG Enhancement (if triggered)**:
   - For requirement reviews or copilot chats, the text is query-embedded.
   - The RAG system searches the active Vector store for matched chunks.
   - Context is injected into the LLM prompt to generate an architecture workbook draft.
7. **Commit & Egress**: Database changes are committed, Prometheus telemetry increments operational counters, and the JSON payload is returned.

---

## 2. Frontend SPA Architecture & Navigation Flows

The frontend is implemented as a high-performance **Single Page Application (SPA)** utilizing a modular architecture to synchronize view states, handle token authorization, toggle panels, and render dashboards.

### Frontend Component Architecture

```mermaid
graph TD
    SPA[static/index.html SPA] -->|Token Validation| AuthMgr[Auth Manager]
    SPA -->|Navigation Tabs| TabState[Tab State Controller]
    SPA -->|Chart.js Rendering| DashboardView[Dashboard View Component]
    SPA -->|Upload Handler| ImportView[Excel Import Engine]
    SPA -->|Chat Stream| CopilotView[AI Copilot Assistant]
    
    AuthMgr -->|Sets headers| APIClient[Vanilla JS Fetch Sync]
    TabState -->|Refreshes panels| APIClient
    ImportView -->|Multipart upload| APIClient
    CopilotView -->|Sends commands| APIClient
    
    APIClient -->|Requests| Backend[FastAPI backend]
```

### Step-by-Step UI Interactions:
1. **Authentication State Check**:
   - On page load, `window.onload` checks for the existence of `token` and `role` in `localStorage`.
   - If missing, the UI renders the **Auth View** panel, allowing users to log in, register, or bypass via Keycloak Mock SSO.
   - If present, it triggers `showAppPanel()` to populate the sidebar options, fetch the user's avatar, and pull the organizations/projects list.
2. **Sidebar View Toggle**:
   - Clicking a sidebar item triggers `showTab(tabName)`.
   - All panels are hidden (`classList.add("hidden")`), and the target tab is made visible (`classList.remove("hidden")`).
   - It updates the header title dynamically and executes a targeted reload function (e.g., `loadReviewsTab()` or `loadIncidentsTab()`) using JWT headers.
3. **Dynamic Role Switching (RBAC Sandbox)**:
   - Users can change roles on-the-fly via the sidebar dropdown.
   - When switched, the role string updates in `localStorage`, and the active panel refreshes immediately. If a non-authorized role accesses the Admin Config tab, the backend returns a `403 Forbidden` error, which is caught and displayed by the UI.
4. **Excel Backlog Import**:
   - The user selects a `.xlsx` or `.csv` file.
   - The UI constructs a `FormData` object and uploads it via `POST /api/v1/projects/{id}/upload`.
   - On success, it triggers `loadBacklogTab()` and `loadProjectData()` to refresh the charts and tables.

---

## 3. Workflow Diagrams

### A. Requirements Gathering & RAG Ingestion Flow
When requirements are submitted, they are indexed into the knowledge base to support future queries by the AI Copilot.

```mermaid
flowchart TD
    A[User pastes Requirement Document] --> B[POST /api/v1/requirements/submit]
    B --> C[Retrieve project details & configurations]
    B --> D[Chunk document content & Compute TF-IDF Vectors]
    D --> E[Store payloads in Active Vector Store FAISS/Qdrant]
    C --> F[Dynamic LLM Router assesses complexity]
    F -->|Small Task| G[Invoke Local Ollama model simulator]
    F -->|Complex Task| H[Invoke Premium API Client OpenAI/Claude/Gemini]
    G --> I[Merge architectural stack recommendations & estimates]
    H --> I
    I --> J[Save parsed Tech Stack and Cloud Costs to SQL database]
    J --> K[Return JSON analysis payload to UI]
```

### B. Architecture Governance Review & Temporal Workflow
The workbook evaluation calculates compliance scores and triggers asynchronous approval tracking.

```mermaid
flowchart TD
    A[Architect audits checklist questions] --> B[Toggle checkbox in UI]
    B --> C[POST /api/v1/reviews/toggle-item/{id}]
    C --> D[SQL update is_checked field]
    D --> E[Compute score: checked_items / total_items * 100]
    E --> F[Update compliance_score & status: Approved/Rework]
    F --> G[Submit checklist review board]
    G --> H[POST /api/v1/reviews/submit-review/{id}]
    H --> I[Mock Temporal orchestrator starts review workflow]
    I --> J[Workflow starts asynchronously, writes to logging telemetry]
    J --> K[Return validation scoring and Temporal workflow ID to client]
```

---

## 4. API Reference: Sample Payloads & Schemas

### A. Authentication
#### Register User (`POST /api/v1/auth/register`)
- **Sample Request Payload**:
```json
{
  "username": "architect_lead",
  "email": "architect_lead@eaarw.com",
  "password": "strongPassword123",
  "role": "Architect"
}
```
- **Sample Response (Success)**:
```json
{
  "id": 2,
  "username": "architect_lead",
  "email": "architect_lead@eaarw.com",
  "role": "Architect"
}
```

#### Login (`POST /api/v1/auth/login`)
- **Sample Request (Form Urlencoded)**:
```http
username=architect_lead&password=strongPassword123
```
- **Sample Response (Success)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "role": "Architect"
}
```

---

### B. Requirements & AI Analysis (`POST /api/v1/requirements/submit`)
- **Sample Request Payload**:
```json
{
  "project_id": 1,
  "doc_name": "Search_Module_BRD.txt",
  "content": "Business Goal: Build a high-performance vector search engine. Non-functional: Must respond within 50ms under 10k RPS. Security: End-to-end data encryption is mandatory. Target budget limit: $300/month."
}
```
- **Sample Response (Success)**:
```json
{
  "project_id": 1,
  "document_name": "Search_Module_BRD.txt",
  "chunks_indexed": 3,
  "ai_analysis": "### Architectural Recommendation\n\n#### 1. Suggested Tech Stack\n* **Primary Framework**: FastAPI (Python 3.12)\n* **Database**: PostgreSQL (relational storage)\n* **Vector Search Engine**: Qdrant Cloud (high-performance vector indexes)\n* **Caching**: Redis (SLA requirements <50ms)\n\n#### 2. RAG Strategy\nImplement dynamic document indexing with text chunking. Use cosine similarity search for matching query contexts.\n\n#### 3. Agentic AI Strategy\nEmploy a routed agent with pre-defined validation hooks before dispatching queries.\n\n#### 4. Cost Estimation\nEstimated Cloud Infrastructure Cost: $280/month.",
  "parsed_tech_stack": "FastAPI (Python 3.12), PostgreSQL, Qdrant Cloud, Redis",
  "parsed_estimated_cost": 280.0
}
```

---

### C. Architecture Board Reviews

#### Seed Review Checklists (`POST /api/v1/reviews/seed`)
- **Sample Request Payload**:
```json
{
  "project_id": 1,
  "name": "Production Gate Review",
  "category": "Readiness",
  "questions": [
    "Is TLS 1.3 enforced on all external endpoints?",
    "Are Prometheus /metrics endpoints accessible?"
  ]
}
```
- **Sample Response (Success)**:
```json
{
  "id": 3,
  "project_id": 1,
  "name": "Production Gate Review",
  "category": "Readiness",
  "status": "Pending Review",
  "items": [
    {
      "id": 5,
      "checklist_id": 3,
      "question": "Is TLS 1.3 enforced on all external endpoints?",
      "is_checked": false,
      "score_weight": 10
    },
    {
      "id": 6,
      "checklist_id": 3,
      "question": "Are Prometheus /metrics endpoints accessible?",
      "is_checked": false,
      "score_weight": 10
    }
  ]
}
```

#### Submit Review Checklist (`POST /api/v1/reviews/submit-review/{checklist_id}`)
- **Sample Response (Success)**:
```json
{
  "checklist_id": 3,
  "score": 100,
  "decision": "Approved",
  "workflow_id": "WF-1-3-architect_lead-5c8e3"
}
```

---

### D. Backlog Excel/CSV Data Import (`POST /api/v1/projects/{project_id}/upload`)

#### Spreadsheet Column Template:
To import backlog items successfully, upload a `.xlsx` or `.csv` file containing the following column headers:

| type | title | description | points | status | priority |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **story** | Code security review | Conduct audit of LLM router parameters. | 5 | To Do | High |
| **defect** | Memory leak on inference | Vector engine consumes excess RAM on high RPS. | 0 | Open | High |

- **Sample JSON Response**:
```json
{
  "success": true,
  "message": "Project data imported successfully.",
  "imported": 2,
  "errors": []
}
```

---

### E. Support & Operational Incidents

#### Log Incident (`POST /api/v1/support/incidents`)
- **Sample Request Payload**:
```json
{
  "project_id": 1,
  "title": "Model rate limiting triggered during load test",
  "severity": "P1",
  "description": "Token limit exceeded on upstream Gemini provider during sprint check delay simulation."
}
```
- **Sample Response (Success)**:
```json
{
  "id": 4,
  "project_id": 1,
  "title": "Model rate limiting triggered during load test",
  "severity": "P1",
  "description": "Token limit exceeded on upstream Gemini provider during sprint check delay simulation.",
  "status": "Open",
  "rca": null,
  "sla_breached": true,
  "created_at": "2026-05-31T23:55:20"
}
```

#### Submit RCA & Resolve Incident (`POST /api/v1/support/incidents/{incident_id}/rca`)
- **Sample Request Payload**:
```json
{
  "rca": "Implemented token bucket rate limiter in front of router and routed fallbacks.",
  "status": "Resolved",
  "sla_breached": false
}
```
- **Sample Response (Success)**:
```json
{
  "id": 4,
  "project_id": 1,
  "title": "Model rate limiting triggered during load test",
  "severity": "P1",
  "description": "Token limit exceeded on upstream Gemini provider during sprint check delay simulation.",
  "status": "Resolved",
  "rca": "Implemented token bucket rate limiter in front of router and routed fallbacks.",
  "sla_breached": false,
  "created_at": "2026-05-31T23:55:20"
}
```

---

### F. Runtime Admin Configurations

#### Batch Update Settings (`POST /api/v1/admin/settings/batch`)
- **Sample Request Payload**:
```json
{
  "DEFAULT_LLM_PROVIDER": "gemini",
  "GEMINI_API_KEY": "AIzaSyCmockKey123456",
  "DEFAULT_VECTOR_STORE": "qdrant",
  "STORAGE_PROVIDER": "s3"
}
```
- **Sample Response (Success)**:
```json
{
  "status": "success",
  "message": "Batch settings updated successfully."
}
```

#### Prometheus Metrics Observability (`GET /metrics`)
- **Sample Response Output (Plain Text)**:
```text
# HELP app_request_count_total Simulated application metric value
# TYPE app_request_count_total gauge
app_request_count_total 142
# HELP app_active_sessions Simulated application metric value
# TYPE app_active_sessions gauge
app_active_sessions 3
# HELP active_storage_provider Simulated application metric value
# TYPE active_storage_provider gauge
active_storage_provider{label="minio"} 1
# HELP compliance_score_gauge Simulated application metric value
# TYPE compliance_score_gauge gauge
compliance_score_gauge 92
```
