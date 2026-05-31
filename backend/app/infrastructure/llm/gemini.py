import httpx
from typing import List
from backend.app.domain.interfaces.llm import LLMClient
from backend.app.infrastructure.llm.simulator import simulate_llm_response

class GeminiProvider(LLMClient):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, prompt: str, system_instruction: str = None, temperature: float = 0.7) -> str:
        if not self.api_key:
            return simulate_llm_response(prompt, "Gemini Pro (Simulated)")
            
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent?key={self.api_key}"
            headers = {"Content-Type": "application/json"}
            
            contents = [{"parts": [{"text": prompt}]}]
            payload = {
                "contents": contents,
                "generationConfig": {"temperature": temperature}
            }
            if system_instruction:
                payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}
                
            response = httpx.post(url, headers=headers, json=payload, timeout=10.0)
            if response.status_code == 200:
                return response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass
            
        return simulate_llm_response(prompt, "Gemini Pro (Simulated - API Error)")

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        if not self.api_key:
            return self._mock_embeddings(texts)
            
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/text-embedding-004:embedContent?key={self.api_key}"
            headers = {"Content-Type": "application/json"}
            
            embeddings = []
            for text in texts:
                payload = {
                    "content": {"parts": [{"text": text}]}
                }
                response = httpx.post(url, headers=headers, json=payload, timeout=5.0)
                if response.status_code == 200:
                    embeddings.append(response.json()["embedding"]["values"])
            if len(embeddings) == len(texts):
                return embeddings
        except Exception:
            pass
            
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
