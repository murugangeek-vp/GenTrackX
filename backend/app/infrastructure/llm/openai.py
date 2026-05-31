import httpx
from typing import List
from backend.app.domain.interfaces.llm import LLMClient
from backend.app.infrastructure.llm.simulator import simulate_llm_response

class OpenAIProvider(LLMClient):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, prompt: str, system_instruction: str = None, temperature: float = 0.7) -> str:
        if not self.api_key:
            return simulate_llm_response(prompt, "OpenAI GPT-4 (Simulated)")
            
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": "gpt-4-turbo",
                "messages": messages,
                "temperature": temperature
            }
            response = httpx.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=10.0)
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
        except Exception:
            pass
            
        return simulate_llm_response(prompt, "OpenAI GPT-4 (Simulated - API Error)")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        if not self.api_key:
            return self._mock_embeddings(texts)
            
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "text-embedding-3-small",
                "input": texts
            }
            response = httpx.post("https://api.openai.com/v1/embeddings", headers=headers, json=payload, timeout=5.0)
            if response.status_code == 200:
                return [item["embedding"] for item in response.json()["data"]]
        except Exception:
            pass
            
        return self._mock_embeddings(texts)

    def _mock_embeddings(self, texts: List[str]) -> List[List[float]]:
        # Generates a pseudo-random 128-dimensional embedding vector based on text hashing.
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
