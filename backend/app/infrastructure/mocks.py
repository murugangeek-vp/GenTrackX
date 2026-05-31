import uuid
import datetime

# Mock Redis Cache
class MockRedisCache:
    _cache = {}

    @classmethod
    def set(cls, key: str, value: str, expire_seconds: int = 3600):
        cls._cache[key] = {
            "value": value,
            "expiry": datetime.datetime.now() + datetime.timedelta(seconds=expire_seconds)
        }
        print(f"[Redis Cache] Set key '{key}' = '{value}' (Expiry: {expire_seconds}s)")
        return True

    @classmethod
    def get(cls, key: str) -> str:
        data = cls._cache.get(key)
        if not data:
            return None
        if datetime.datetime.now() > data["expiry"]:
            del cls._cache[key]
            return None
        print(f"[Redis Cache] Cache hit for key '{key}'")
        return data["value"]

# Mock RabbitMQ Task Queue
class MockRabbitMQ:
    @classmethod
    def publish_message(cls, queue_name: str, payload: dict):
        msg_id = str(uuid.uuid4())[:8]
        print(f"[RabbitMQ] Message published to queue '{queue_name}' [ID: {msg_id}]: {payload}")
        return msg_id

# Mock Temporal Workflow Orchestration
class MockTemporalWorkflow:
    @classmethod
    def start_architecture_review_workflow(cls, project_id: int, review_id: int, architect_name: str) -> str:
        workflow_id = f"wf_review_{review_id}_{str(uuid.uuid4())[:8]}"
        print(f"[Temporal Workflow] Started review workflow '{workflow_id}' for project {project_id}.")
        print(f"  - Activity 1: Notify Architect '{architect_name}' -> Done")
        print(f"  - Activity 2: Validate Security Checklist Compliance -> Done")
        print(f"  - Activity 3: Schedule Review Board Discussion -> Pending approval")
        return workflow_id

# Mock Keycloak SSO Authentication
class MockKeycloakSSO:
    @classmethod
    def authenticate_user(cls, username: str, role: str) -> dict:
        token_id = str(uuid.uuid4())
        print(f"[Keycloak SSO] User '{username}' authenticated successfully via SSO.")
        return {
            "sso_token": f"keycloak_access_token_{token_id[:12]}",
            "realm": "eaarw",
            "preferred_username": username,
            "roles": [role, "EAARW_USER"],
            "session_state": token_id
        }

# Mock OpenTelemetry & Prometheus Observability
class MockObservability:
    @classmethod
    def get_prometheus_metrics(cls) -> dict:
        return {
            "http_requests_total": 412,
            "http_request_duration_seconds_bucket": {"le_0.1": 380, "le_0.5": 28, "le_1.0": 4, "inf": 0},
            "active_db_connections": 3,
            "redis_cache_hits_total": 142,
            "redis_cache_misses_total": 12,
            "rabbitmq_queue_depth": 0,
            "temporal_active_workflows": 1,
            "ai_copilot_tokens_processed": 18240,
            "rag_document_chunks_indexed": 48
        }
