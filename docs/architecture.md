# Software Architecture Design: EAARW Platform

This document describes the software architecture of the **Enterprise Agentic AI Architecture Review Workbook (EAARW)**.

## Architectural Styles & Standards
1. **Domain-Driven Design (DDD)**: Grouped by bounded contexts.
2. **Clean Architecture**: Domain layer (innermost) contains business rules and interfaces. Infrastructure (outermost) handles concrete implementations.
3. **CQRS (Command Query Responsibility Segregation)**:
   - Commands (e.g. `CreateProject`, `SubmitReview`) mutate state.
   - Queries (e.g. `GetDashboardMetrics`) retrieve view-optimized state.
4. **Dependency Injection**: Inversion of control via FastAPI depends injections.

## Component Overview
~~~~~~~~
```mermaid
graph TD
    UI[HTML5 SPA / Next.js] -->|HTTPS REST| API[FastAPI Gateway]
    API -->|DI Resolvers| Core[Domain Interfaces]
    Core -->|Implements| Infra[Infrastructure Providers]
    
    Infra -->|Read/Write Settings| DB[(SQLite / PostgreSQL)]
    Infra -->|dynamic embed/completion| LLM[Ollama Router / OpenAI / Claude]
    Infra -->|similarity search| Vector[FAISS Index / Qdrant]
    Infra -->|file uploads| Storage[MinIO / S3 Provider]
    Infra -->|async approvals| Temporal[Temporal Orchestration Mock]
    Infra -->|message queue| RabbitMQ[RabbitMQ Tasks Mock]
```

## Hot-Swappable Runtime Providers
Admin overrides are persisted in the `settings` database table. On every transaction, the settings service fetches the active provider:
- **LLM router**: Dynamic routing based on complexity (Small tasks to Ollama, Complex tasks to premium).
- **Vector DB**: Switches from FAISS to Pinecone/Qdrant dynamically.
- **Storage**: Reroutes file streams between MinIO, S3, Azure Blob, and GCS on the fly.
