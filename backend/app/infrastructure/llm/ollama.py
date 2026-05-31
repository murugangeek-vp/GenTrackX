import httpx
from typing import List
from backend.app.domain.interfaces.llm import LLMClient
from backend.app.infrastructure.llm.simulator import simulate_llm_response

class OllamaLLMProvider(LLMClient):
    def __init__(self, api_url: str, model_name: str):
        self.api_url = api_url
        self.model_name = model_name

    def generate(self, prompt: str, system_instruction: str = None, temperature: float = 0.7) -> str:
        try:
            # Attempt to call local Ollama instance
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature}
            }
            if system_instruction:
                payload["system"] = system_instruction
                
            response = httpx.post(f"{self.api_url}/api/generate", json=payload, timeout=5.0)
            if response.status_code == 200:
                return response.json().get("response", "")
        except Exception:
            pass
            
        # Offline/Unreachable Fallback
        return simulate_llm_response(prompt, "Ollama Local (Simulated)")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        try:
            embeddings = []
            for text in texts:
                response = httpx.post(
                    f"{self.api_url}/api/embeddings", 
                    json={"model": self.model_name, "prompt": text}, 
                    timeout=5.0
                )
                if response.status_code == 200:
                    embeddings.append(response.json().get("embedding", []))
            if len(embeddings) == len(texts):
                return embeddings
        except Exception:
            pass
            
        # Fallback to local mock embeddings
        return self._mock_embeddings(texts)

    def _mock_embeddings(self, texts: List[str]) -> List[List[float]]:
        # Generates a pseudo-random, deterministic 128-dimensional embedding vector based on text hashing.
        import hashlib
        results = []
        for text in texts:
            h = hashlib.md5(text.encode("utf-8")).hexdigest()
            # Convert hash characters to floats
            vec = []
            for i in range(128):
                char_idx = i % 32
                val = int(h[char_idx], 16) / 15.0  # Normalize to 0-1
                vec.append(val)
            results.append(vec)
        return results
