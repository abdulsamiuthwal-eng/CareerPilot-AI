import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)


class ChromaDBClient:
    def __init__(self):
        self._client = None
        self._initialized = False

    async def connect(self):
        try:
            import chromadb
            from chromadb.config import Settings as ChromaSettings
            self._client = chromadb.HttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            self._initialized = True
            logger.info("ChromaDB connected")
        except ImportError:
            logger.warning("chromadb not installed, using FAISS fallback")
        except Exception as e:
            logger.warning(f"ChromaDB connection failed: {e}, using FAISS fallback")

    async def disconnect(self):
        self._client = None
        self._initialized = False

    @property
    def client(self):
        if not self._initialized or not self._client:
            raise RuntimeError("ChromaDB not connected")
        return self._client

    async def get_or_create_collection(self, name: str = None, embedding_function=None):
        collection_name = name or settings.CHROMA_COLLECTION_DEFAULT
        try:
            return self.client.get_or_create_collection(
                name=collection_name,
                embedding_function=embedding_function,
            )
        except Exception as e:
            logger.error(f"Failed to get/create collection: {e}")
            raise

    async def add_vectors(
        self,
        collection_name: str,
        ids: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict]] = None,
        documents: Optional[List[str]] = None,
    ):
        collection = await self.get_or_create_collection(collection_name)
        collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents,
        )

    async def query_vectors(
        self,
        collection_name: str,
        query_embeddings: List[List[float]],
        n_results: int = 10,
        filter: Optional[Dict] = None,
    ) -> Dict:
        collection = await self.get_or_create_collection(collection_name)
        return collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results,
            where=filter,
        )

    async def delete_vectors(self, collection_name: str, ids: List[str]):
        collection = await self.get_or_create_collection(collection_name)
        collection.delete(ids=ids)

    async def count_vectors(self, collection_name: str) -> int:
        collection = await self.get_or_create_collection(collection_name)
        return collection.count()

    async def health(self) -> dict:
        try:
            count = await self.count_vectors(settings.CHROMA_COLLECTION_DEFAULT)
            return {"status": "healthy", "vector_count": count}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}


chroma_client = ChromaDBClient()


class FAISSVectorStore:
    def __init__(self):
        self._index = None
        self._id_map = {}
        self._metadata_map = {}
        self._dimension = 384

    async def add_vectors(self, ids: List[str], embeddings: List[List[float]], metadatas: Optional[List[Dict]] = None):
        import numpy as np
        import faiss
        if self._index is None:
            self._dimension = len(embeddings[0])
            self._index = faiss.IndexFlatIP(self._dimension)
        vectors = np.array(embeddings).astype(np.float32)
        self._index.add(vectors)
        for i, vid in enumerate(ids):
            start = self._index.ntotal - len(ids) + i
            self._id_map[start] = vid
            if metadatas and i < len(metadatas):
                self._metadata_map[vid] = metadatas[i]

    async def query(self, query_embedding: List[float], k: int = 10):
        import numpy as np
        if self._index is None or self._index.ntotal == 0:
            return []
        query = np.array([query_embedding]).astype(np.float32)
        scores, indices = self._index.search(query, k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0 and idx in self._id_map:
                vid = self._id_map[idx]
                results.append({
                    "id": vid,
                    "score": float(score),
                    "metadata": self._metadata_map.get(vid, {}),
                })
        return results

    async def health(self) -> dict:
        return {
            "status": "healthy" if self._index else "empty",
            "vector_count": self._index.ntotal if self._index else 0,
            "dimension": self._dimension,
        }


faiss_store = FAISSVectorStore()
