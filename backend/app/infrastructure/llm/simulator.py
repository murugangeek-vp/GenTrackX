import re

def simulate_llm_response(prompt: str, provider_name: str) -> str:
    prompt_lower = prompt.lower()
    
    # 1. Architecture Recommendation Engine Prompt
    if "architecture recommendation" in prompt_lower or "tech stack" in prompt_lower or "suggested architecture" in prompt_lower:
        return f"""### [AI Assistant] Architecture Recommendation ({provider_name})

Based on the uploaded requirements, here is the suggested enterprise architecture:

#### 1. Architecture Pattern
* **Pattern**: Event-Driven Clean Architecture with Domain-Driven Design (DDD) & CQRS.
* **Rationale**: Decoupled domain contexts, read-write separation (CQRS) for high responsiveness, and asynchronous message brokers for scalability.

#### 2. Suggested Tech Stack
* **Frontend**: Next.js 14+ (App Router), TypeScript, Tailwind CSS, ShadCN UI, Chart.js.
* **Backend**: FastAPI (Python 3.12+), SQLAlchemy 2.0, Pydantic v2.
* **Database**: PostgreSQL (Primary Transactional), Redis (Caching/Session), RabbitMQ (Task Queue).
* **Workflows**: Temporal.io for durable, stateful execution of review approvals.

#### 3. RAG & Agent Strategy
* **Vector DB**: Qdrant (Single-node cluster default, transition to Managed cloud).
* **Embedding Model**: `text-embedding-3-small` or local `bge-large-en-v1.5`.
* **Agent Framework**: LangGraph / AutoGen for multi-agent architecture reviews.
* **RAG Strategy**: Hierarchical chunking (500-char chunks, 100-char overlap) with BM25 + Vector Hybrid search and Cohere Rerank.

#### 4. Security & Compliance
* **Auth**: Keycloak SSO / OAuth2 + OpenID Connect.
* **Controls**: Role-Based Access Control (RBAC), TLS 1.3 encryption, Vault for secret management.

#### 5. Estimated Cloud Infrastructure Cost
* **Dev/Staging**: ~$180/month (Managed DB, small instances).
* **Production (High Availability)**: ~$1,450/month (Kubernetes, Multi-AZ PostgreSQL, Redis Cluster).
"""

    # 2. Risk & Sprint Forecasts Prompt
    elif "sprint risk" in prompt_lower or "risk analysis" in prompt_lower or "forecast" in prompt_lower:
        return f"""### [AI Assistant] Sprint Risk & Velocity Forecast ({provider_name})

Analyzing project history and current task status:

#### 1. Sprint Risk Evaluation
* **Risk Score**: **Yellow (Moderate Risk)**.
* **Key Risk**: Story completion rate is lagging behind schedule. 2 developers have blockers on API integration.
* **Bottleneck**: Database migration is blocking testing on QA environment.

#### 2. Velocity Trend & Forecast
* **Average Velocity**: 28 story points per sprint.
* **Current Sprint Commitment**: 35 story points.
* **Delivery Forecast**: Expected completion of **31 story points** (88% success rate). 1 non-critical story may spill over.

#### 3. Recommended Actions
1. **Unblock Devs**: Re-allocate Senior Architect to assist with API integration.
2. **Postpone Story EAARW-104**: Push the minor UI refinement to the next sprint.
"""

    # 3. Weekly Status / Executive Reports
    elif "status report" in prompt_lower or "weekly report" in prompt_lower:
        return f"""### [AI Assistant] Executive Weekly Status Report ({provider_name})

**Reporting Period**: Current Week
**Project Status Summary**:

| Metric | Target | Actual | Health |
| :--- | :--- | :--- | :--- |
| Project Health | Green | Green | Stable |
| Sprint Completion | 90%+ | 94% | Excellent |
| Compliance Score | 85+ | 92 | Approved |
| Open Defects | < 5 | 2 | Low Risk |

#### Key Achievements This Week
* Successfully integrated Keycloak SSO mock flow.
* Configured dynamic runtime settings for SQLite database configuration.
* Ran automated test cases verifying the RAG similarity index.

#### Next Week's Objectives
* Deploy containerized version to testing workspace.
* Hook up real OpenAI / Claude models via API panel.
* Execute Playwright UI tests for the workbook checklists.
"""

    # 4. Action Creation Command
    elif "create task" in prompt_lower or "create action item" in prompt_lower:
        # Extract title if possible
        match = re.search(r'(?:create task|create action item)\s+(?:for|named|called)?\s*["\']?([^"\']+)["\']?', prompt, re.IGNORECASE)
        task_name = match.group(1) if match else "New Copilot Task"
        return f"""### [AI Assistant] Action Item Created ({provider_name})

I have created a new task in the system:
* **Title**: {task_name.strip()}
* **Assignee**: (Unassigned)
* **Status**: To Do
* **Source**: AI Copilot Action

*You can view this task on the Project Management panel.*
"""

    # 5. Architecture Review Checklist Evaluation
    elif "checklist" in prompt_lower or "score" in prompt_lower or "compliance" in prompt_lower:
        return f"""### [AI Assistant] Checklist Compliance Assessment ({provider_name})

Workbook compliance analysis:
* **Total Checked Items**: 8 / 10
* **Current Score**: **80/100**
* **Review Status**: **Conditional Approval**

#### Missing Requirements:
1. **Security**: Multi-Factor Authentication (MFA) must be verified and enabled.
2. **Observability**: Prometheus metrics path `/metrics` is not configured in endpoints.

*Please resolve these items to achieve Full Approval.*
"""

    # 6. Default general Copilot chat
    else:
        return f"""### [AI Assistant] Copilot Response ({provider_name})

Hello! I am your **EAARW Copilot** powered by {provider_name}. 

I have full context of your enterprise projects, architectures, active checklists, team status, and incident logs. 

You can ask me questions like:
* "Generate architecture recommendation for a microservices app"
* "Review current sprint risks and velocity forecasts"
* "Create action item for OAuth2 configuration"
* "Generate weekly status report"

How can I help you today?
"""
