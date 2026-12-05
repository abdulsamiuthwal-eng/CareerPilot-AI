import uuid
import json
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Tuple
from pathlib import Path

import numpy as np

from app.services.rag.embeddings import EmbeddingFactory, embedding_service as default_embedding


class VectorStore(ABC):
    @abstractmethod
    async def insert(self, collection: str, vectors: List[List[float]], metadata: List[Dict], ids: List[str] = None) -> List[str]:
        pass

    @abstractmethod
    async def search(self, collection: str, query_vector: List[float], top_k: int = 10, filter: Dict = None) -> List[Dict]:
        pass

    @abstractmethod
    async def delete(self, collection: str, ids: List[str]) -> bool:
        pass

    @abstractmethod
    async def update(self, collection: str, id: str, vector: List[float], metadata: Dict = None) -> bool:
        pass

    @abstractmethod
    async def list_collections(self) -> List[str]:
        pass


class FAISSStore(VectorStore):
    def __init__(self, storage_path: str = None):
        self.storage_path = Path(storage_path or "data/vector_store")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._collections = {}

    def _get_collection_path(self, collection: str) -> Path:
        return self.storage_path / f"{collection}.json"

    def _load_collection(self, collection: str) -> dict:
        path = self._get_collection_path(collection)
        if path.exists():
            return json.loads(path.read_text())
        return {"vectors": [], "metadata": [], "ids": []}

    def _save_collection(self, collection: str, data: dict):
        path = self._get_collection_path(collection)
        path.write_text(json.dumps(data, default=str))

    async def insert(self, collection: str, vectors: List[List[float]], metadata: List[Dict], ids: List[str] = None) -> List[str]:
        data = self._load_collection(collection)
        result_ids = []
        for i, vec in enumerate(vectors):
            doc_id = ids[i] if ids and i < len(ids) else str(uuid.uuid4())
            data["vectors"].append(vec)
            data["metadata"].append(metadata[i] if i < len(metadata) else {})
            data["ids"].append(doc_id)
            result_ids.append(doc_id)
        self._save_collection(collection, data)
        return result_ids

    async def search(self, collection: str, query_vector: List[float], top_k: int = 10, filter: Dict = None) -> List[Dict]:
        data = self._load_collection(collection)
        if not data["vectors"]:
            return []

        query_np = np.array(query_vector, dtype=np.float32)
        vectors_np = np.array(data["vectors"], dtype=np.float32)

        scores = np.dot(vectors_np, query_np) / (
            np.linalg.norm(vectors_np, axis=1) * np.linalg.norm(query_np) + 1e-10
        )

        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            if filter:
                meta = data["metadata"][idx]
                if not all(meta.get(k) == v for k, v in filter.items()):
                    continue
            results.append({
                "id": data["ids"][idx],
                "score": float(scores[idx]),
                "metadata": data["metadata"][idx],
            })
        return results

    async def delete(self, collection: str, ids: List[str]) -> bool:
        data = self._load_collection(collection)
        ids_set = set(ids)
        new_data = {"vectors": [], "metadata": [], "ids": []}
        for i, doc_id in enumerate(data["ids"]):
            if doc_id not in ids_set:
                new_data["vectors"].append(data["vectors"][i])
                new_data["metadata"].append(data["metadata"][i])
                new_data["ids"].append(doc_id)
        self._save_collection(collection, new_data)
        return True

    async def update(self, collection: str, id: str, vector: List[float], metadata: Dict = None) -> bool:
        data = self._load_collection(collection)
        for i, doc_id in enumerate(data["ids"]):
            if doc_id == id:
                data["vectors"][i] = vector
                if metadata:
                    data["metadata"][i].update(metadata)
                self._save_collection(collection, data)
                return True
        return False

    async def list_collections(self) -> List[str]:
        return [f.stem for f in self.storage_path.glob("*.json")]


class VectorStoreFactory:
    _instances = {}

    @classmethod
    def get_store(cls, store_type: str = "faiss", **kwargs) -> VectorStore:
        if store_type not in cls._instances:
            if store_type == "faiss":
                cls._instances[store_type] = FAISSStore(**kwargs)
            else:
                cls._instances[store_type] = FAISSStore(**kwargs)
        return cls._instances[store_type]
