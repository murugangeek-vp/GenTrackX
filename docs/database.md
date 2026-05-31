# Database Schema Design

This document details the database architecture of the EAARW platform, supporting both SQLite and PostgreSQL.

## Entity Relationship Details

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ PROJECTS : contains
    PROJECTS ||--o{ SPRINTS : tracks
    PROJECTS ||--o{ RISKS : details
    PROJECTS ||--o{ INCIDENTS : records
    PROJECTS ||--o{ CHECKLISTS : validates
    SPRINTS ||--o{ USER_STORIES : commits
    USER_STORIES ||--o{ TASKS : contains
    USERS ||--o{ TASKS : assigned-to
    SETTINGS ||--o| SETTINGS : controls-runtime
```

## Tables & Fields Schema

### 1. `settings`
Global runtime config overrides:
- `id` (INT, Primary Key)
- `key` (VARCHAR, Unique index)
- `value` (TEXT)
- `description` (VARCHAR)
- `updated_at` (TIMESTAMP)

### 2. `organizations`
- `id` (INT, Primary Key)
- `name` (VARCHAR, Unique index)
- `description` (TEXT)

### 3. `users`
RBAC security records:
- `id` (INT, Primary Key)
- `username` (VARCHAR, Unique index)
- `email` (VARCHAR, Unique index)
- `hashed_password` (VARCHAR)
- `role` (VARCHAR) - Roles: Admin, Architect, Manager, Developer, QA, Support

### 4. `projects`
- `id` (INT, Primary Key)
- `org_id` (INT, Foreign Key)
- `name` (VARCHAR)
- `compliance_score` (INT) - 0-100
- `health_status` (VARCHAR) - Green, Amber, Red
- `tech_stack` (VARCHAR)
- `estimated_cost` (FLOAT)

### 5. `sprints`
- `id` (INT, Primary Key)
- `project_id` (INT, Foreign Key)
- `name` (VARCHAR)
- `status` (VARCHAR)
- `target_velocity` (INT)
- `actual_velocity` (INT)

### 6. `user_stories`
- `id` (INT, Primary Key)
- `project_id` (INT, Foreign Key)
- `sprint_id` (INT, Foreign Key)
- `title` (VARCHAR)
- `points` (INT)
- `status` (VARCHAR)
- `priority` (VARCHAR)

### 7. `incidents`
- `id` (INT, Primary Key)
- `project_id` (INT, Foreign Key)
- `severity` (VARCHAR) - P1, P2, P3, P4
- `status` (VARCHAR) - Open, Resolved, Closed
- `rca` (TEXT) - Root Cause Analysis details
- `sla_breached` (BOOLEAN)
