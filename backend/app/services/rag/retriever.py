from typing import List, Optional, Dict, Any
from app.services.rag.embeddings import EmbeddingFactory
from app.services.rag.vector_store import VectorStoreFactory
from app.services.rag.document_processor import DocumentChunk


class RAGRetriever:
    def __init__(self, embedding_provider: str = None, store_type: str = "faiss"):
        self.embedding = EmbeddingFactory.get_embedding(embedding_provider)
        self.store = VectorStoreFactory.get_store(store_type)

    async def index_chunks(self, collection: str, chunks: List[DocumentChunk]) -> List[str]:
        texts = [c.text for c in chunks]
        vectors = await self.embedding.embed(texts)
        metadata = [c.metadata for c in chunks]
        ids = [c.id for c in chunks]
        return await self.store.insert(collection, vectors, metadata, ids)

    async def search(self, collection: str, query: str, top_k: int = 10, filter: Dict = None) -> List[Dict]:
        query_vector = await self.embedding.embed_query(query)
        return await self.store.search(collection, query_vector, top_k, filter)

    async def hybrid_search(self, collection: str, query: str, top_k: int = 10, keyword_weight: float = 0.3) -> List[Dict]:
        semantic_results = await self.search(collection, query, top_k)
        query_lower = query.lower()
        query_terms = set(query_lower.split())

        for r in semantic_results:
            meta_text = str(r.get("metadata", {})).lower()
            term_matches = sum(1 for t in query_terms if t in meta_text)
            keyword_score = term_matches / max(len(query_terms), 1)
            r["score"] = (1 - keyword_weight) * r["score"] + keyword_weight * keyword_score

        semantic_results.sort(key=lambda x: x["score"], reverse=True)
        return semantic_results[:top_k]

    async def delete_from_collection(self, collection: str, ids: List[str]) -> bool:
        return await self.store.delete(collection, ids)

    async def list_collections(self) -> List[str]:
        return await self.store.list_collections()


rag_retriever = RAGRetriever()
