import httpx
from typing import List
from backend.app.domain.interfaces.llm import LLMClient
from backend.app.infrastructure.llm.simulator import simulate_llm_response

class ClaudeProvider(LLMClient):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, prompt: str, system_instruction: str = None, temperature: float = 0.7) -> str:
        if not self.api_key:
            return simulate_llm_response(prompt, "Claude 3.5 Sonnet (Simulated)")
            
        try:
            headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }
            messages = [{"role": "user", "content": prompt}]
            payload = {
                "model": "claude-3-5-sonnet-20240620",
                "messages": messages,
                "max_tokens": 4000,
                "temperature": temperature
            }
            if system_instruction:
                payload["system"] = system_instruction
                
            response = httpx.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload, timeout=10.0)
            if response.status_code == 200:
                return response.json()["content"][0]["text"]
        except Exception:
            pass
            
        return simulate_llm_response(prompt, "Claude 3.5 Sonnet (Simulated - API Error)")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        # Anthropic does not have a native public embeddings API endpoint.
        # So we fall back to a mock local embedding function.
        return self._mock_embeddings(texts)

    def _mock_embeddings(self, texts: List[str]) -> List[List[float]]:
        import hashlib
        results = []
        for text in texts:
            h = hashlib.md5(text.encode("utf-8")).hexdigest()
            vec = []
            for i in range(128):
                char_idx = i % 32
                val = int(h[char_idx], 16) / 15.0
                vec.append(val)
            results.append(vec)
        return results
