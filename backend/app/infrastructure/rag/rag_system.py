from sqlalchemy.orm import Session
from typing import List, Dict, Any
import hashlib
from backend.app.infrastructure.llm.router import get_llm_client
from backend.app.infrastructure.vector.resolver import get_vector_store

class RAGSystem:
    def __init__(self, db: Session):
        self.db = db
        self.llm_client = get_llm_client(db)
        self.vector_store = get_vector_store(db)

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        words = text.split()
        chunks = []
        i = 0
        while i < len(words):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
            i += (chunk_size - overlap)
        return chunks

    def ingest_document(self, project_id: int, doc_name: str, content: str) -> int:
        """Chunks a document, embeds the chunks, and indexes them in the active Vector Store."""
        chunks = self._chunk_text(content)
        if not chunks:
            return 0
            
        embeddings = self.llm_client.get_embeddings(chunks)
        
        vectors = []
        payloads = []
        ids = []
        
        for idx, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            chunk_id = f"proj_{project_id}_doc_{hashlib.md5(doc_name.encode('utf-8')).hexdigest()[:8]}_{idx}"
            vectors.append(emb)
            payloads.append({
                "project_id": project_id,
                "document_name": doc_name,
                "text": chunk
            })
            ids.append(chunk_id)
            
        collection_name = f"project_{project_id}_kb"
        success = self.vector_store.add_vectors(collection_name, vectors, payloads, ids)
        return len(chunks) if success else 0

    def query_knowledge_base(self, project_id: int, query: str, limit: int = 3) -> str:
        """Embeds the query, searches the active Vector Store, and merges results into a single context string."""
        collection_name = f"project_{project_id}_kb"
        query_vector = self.llm_client.get_embeddings([query])[0]
        
        try:
            matches = self.vector_store.search_similarity(collection_name, query_vector, limit)
        except Exception as e:
            print(f"[RAG] Search failed: {str(e)}")
            matches = []
            
        if not matches:
            return "No relevant documentation found in project knowledge base."
            
        context_parts = []
        for idx, match in enumerate(matches):
            text = match.get("text", "")
            doc = match.get("document_name", "Unknown Document")
            score = match.get("_score", 0.0)
            context_parts.append(f"--- Context {idx+1} (Source: {doc}, Relevance: {score:.2f}) ---\n{text}")
            
        return "\n\n".join(context_parts)

    def generate_with_rag(self, project_id: int, query: str) -> str:
        """Retrieves matching context and uses the LLM Router to generate a RAG-augmented answer."""
        context = self.query_knowledge_base(project_id, query)
        
        system_instruction = (
            "You are an expert AI Architecture Review assistant. "
            "Use the provided context to answer the user's question. "
            "If the context doesn't contain the answer, use your pre-trained knowledge but note that it is outside the workspace documentation."
        )
        
        prompt = (
            f"Context from Project Documentation:\n\n{context}\n\n"
            f"User Question: {query}\n\n"
            f"Provide a clear, detailed architectural answer based on the context above."
        )
        
        return self.llm_client.generate(prompt, system_instruction, temperature=0.5)
