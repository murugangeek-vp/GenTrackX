from sqlalchemy.orm import Session
from backend.app.domain.interfaces.llm import LLMClient
from backend.app.infrastructure.db.settings_service import SettingsService
from backend.app.infrastructure.llm.ollama import OllamaLLMProvider
from backend.app.infrastructure.llm.openai import OpenAIProvider
from backend.app.infrastructure.llm.gemini import GeminiProvider
from backend.app.infrastructure.llm.claude import ClaudeProvider

class DynamicModelRouter(LLMClient):
    def __init__(self, db: Session):
        self.db = db

    def _get_client_by_name(self, provider_name: str) -> LLMClient:
        provider_name = provider_name.lower()
        if provider_name == "openai":
            key = SettingsService.get_setting(self.db, "OPENAI_API_KEY")
            return OpenAIProvider(key)
        elif provider_name == "gemini":
            key = SettingsService.get_setting(self.db, "GEMINI_API_KEY")
            return GeminiProvider(key)
        elif provider_name == "claude":
            key = SettingsService.get_setting(self.db, "CLAUDE_API_KEY")
            return ClaudeProvider(key)
        else: # Default is Ollama
            url = SettingsService.get_setting(self.db, "OLLAMA_API_URL") or "http://localhost:11434"
            model = SettingsService.get_setting(self.db, "OLLAMA_MODEL") or "llama3"
            return OllamaLLMProvider(url, model)

    def get_active_client(self, complexity: str = "small") -> LLMClient:
        """
        Dynamically route based on active settings and task complexity.
        If task is 'complex' and a premium model key is available, route to premium model.
        Otherwise, route to the default provider.
        """
        default_provider = SettingsService.get_setting(self.db, "DEFAULT_LLM_PROVIDER").lower()
        
        # Complexity routing logic: if complex, try to upgrade to a premium provider if configured
        if complexity == "complex" and default_provider == "ollama":
            # Check if any premium provider is configured
            openai_key = SettingsService.get_setting(self.db, "OPENAI_API_KEY")
            claude_key = SettingsService.get_setting(self.db, "CLAUDE_API_KEY")
            gemini_key = SettingsService.get_setting(self.db, "GEMINI_API_KEY")
            
            if openai_key:
                print("[Model Router] Routing complex task to OpenAI (Upgraded from local model).")
                return OpenAIProvider(openai_key)
            elif claude_key:
                print("[Model Router] Routing complex task to Claude (Upgraded from local model).")
                return ClaudeProvider(claude_key)
            elif gemini_key:
                print("[Model Router] Routing complex task to Gemini (Upgraded from local model).")
                return GeminiProvider(gemini_key)

        # Fallback to configured default provider
        return self._get_client_by_name(default_provider)

    def generate(self, prompt: str, system_instruction: str = None, temperature: float = 0.7) -> str:
        # Determine complexity dynamically from the prompt length or content
        complexity = "complex" if len(prompt) > 500 or "architecture" in prompt.lower() or "review" in prompt.lower() else "small"
        client = self.get_active_client(complexity)
        return client.generate(prompt, system_instruction, temperature)

    def get_embeddings(self, texts: list[str]) -> list[list[float]]:
        client = self.get_active_client("small")
        return client.get_embeddings(texts)

def get_llm_client(db: Session) -> LLMClient:
    return DynamicModelRouter(db)
