import json
import time
import hashlib
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from pathlib import Path

import httpx

from app.core.config import settings


class EmbeddingService(ABC):
    @abstractmethod
    async def embed(self, texts: List[str]) -> List[List[float]]:
        pass

    @abstractmethod
    async def embed_query(self, text: str) -> List[float]:
        pass

    @abstractmethod
    def get_dimension(self) -> int:
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        pass


class SentenceTransformerEmbedding(EmbeddingService):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None
        self._dimension = 384

    async def _lazy_load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        await self._lazy_load()
        embeddings = self._model.encode(texts, show_progress_bar=False)
        return [e.tolist() for e in embeddings]

    async def embed_query(self, text: str) -> List[float]:
        await self._lazy_load()
        return self._model.encode(text).tolist()

    def get_dimension(self) -> int:
        return self._dimension

    def get_model_name(self) -> str:
        return self.model_name


class OpenAIEmbedding(EmbeddingService):
    def __init__(self, model_name: str = "text-embedding-3-small"):
        self.model_name = model_name
        self.api_key = settings.OPENAI_API_KEY
        self._dimension = 1536 if "small" in model_name else 3072

    async def embed(self, texts: List[str]) -> List[List[float]]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://api.openai.com/v1/embeddings",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"model": self.model_name, "input": texts},
            )
            resp.raise_for_status()
            data = resp.json()
        results = sorted(data["data"], key=lambda x: x["index"])
        return [r["embedding"] for r in results]

    async def embed_query(self, text: str) -> List[float]:
        result = await self.embed([text])
        return result[0] if result else []

    def get_dimension(self) -> int:
        return self._dimension

    def get_model_name(self) -> str:
        return self.model_name


class BGEEmbedding(EmbeddingService):
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        self.model_name = model_name
        self._model = None
        self._dimension = 384

    async def _lazy_load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        await self._lazy_load()
        prefixed = [f"Represent this sentence: {t}" for t in texts]
        embeddings = self._model.encode(prefixed, show_progress_bar=False)
        return [e.tolist() for e in embeddings]

    async def embed_query(self, text: str) -> List[float]:
        await self._lazy_load()
        return self._model.encode(f"Represent this sentence: {text}").tolist()

    def get_dimension(self) -> int:
        return self._dimension

    def get_model_name(self) -> str:
        return self.model_name


class EmbeddingFactory:
    _instances = {}

    @classmethod
    def get_embedding(cls, provider: str = None) -> EmbeddingService:
        provider = provider or "sentence_transformers"
        if provider not in cls._instances:
            if provider == "openai":
                cls._instances[provider] = OpenAIEmbedding()
            elif provider == "bge":
                cls._instances[provider] = BGEEmbedding()
            else:
                cls._instances[provider] = SentenceTransformerEmbedding()
        return cls._instances[provider]

    @classmethod
    def get_embedding_hash(cls, text: str, provider: str = None) -> str:
        model = cls.get_embedding(provider).get_model_name()
        return hashlib.sha256(f"{model}:{text}".encode()).hexdigest()


embedding_service = EmbeddingFactory()
