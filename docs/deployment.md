# Production Deployment Guide

This guide details deployment strategies, Canary releases, and rollback plans.

## Infrastructure Setup
1. Deploy containers using the orchestrator definition inside `docker/docker-compose.yml` or porting deployment specs to Kubernetes Helm charts.
2. Hook up active environment variables matching the `.env` values to production services:
   - Exchange SQLite for a High-Availability PostgreSQL database cluster.
   - Exchange FAISS for a Qdrant or Pinecone vector database.
   - Set real API keys for OpenAI, Anthropic, or Gemini models.
   - Install and point to real Keycloak, Redis, RabbitMQ, and Temporal namespaces.

## Blue-Green Deployment Strategy
To guarantee 99.9%+ availability:
- **Blue Environment**: Active production traffic host.
- **Green Environment**: Idle deploy target hosting new builds.
- Route traffic via reverse-proxy Nginx or load balancer. After running integration verification scripts on Green, hot-swap target routing to Green. Keep Blue active for 2 hours to support instant rollbacks if error budgets spike.

## Canary Releases
1. Deploy new container tags serving only 10% of total ingress requests.
2. Monitor Loki logs and Grafana dashboard trends:
   - Check error rates on `/api/v1` routes.
   - Check latency on vector search requests.
3. If healthy, scale up Canary to 50%, then 100%. If errors are detected, roll back load balancer routing to stable versions immediately.

## Backup & Disaster Recovery
- **Database Backup**: Run weekly pg_dump crontab jobs, pushing encrypted binary copies to S3 bucket.
- **RAG Vector Indexes**: Enable snapshot snapshots in Qdrant configs and save snapshot files to S3.
- **RTO / RPO**: Target Recovery Time Objective is under 4 hours, and Recovery Point Objective is under 24 hours.
