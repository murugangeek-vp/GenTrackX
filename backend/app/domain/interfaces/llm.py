from abc import ABC, abstractmethod
from typing import List

class LLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_instruction: str = None, temperature: float = 0.7) -> str:
        """Generates a text completion response for the given prompt."""
        pass

    @abstractmethod
    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generates list of vector embeddings for the provided texts."""
        pass
