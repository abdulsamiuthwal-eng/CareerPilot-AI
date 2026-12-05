import json
import time
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Tuple

import httpx

from app.core.config import settings


class AIProviderBase(ABC):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        self.model = model
        self.temperature = temperature or settings.AI_TEMPERATURE
        self.max_tokens = max_tokens or settings.AI_MAX_TOKENS

    @abstractmethod
    async def generate(
        self, prompt: str, system_prompt: Optional[str] = None, **kwargs
    ) -> Tuple[str, Dict[str, Any]]:
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        pass


class GroqProvider(AIProviderBase):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        super().__init__(model or settings.GROQ_MODEL, temperature, max_tokens)
        self.api_key = settings.GROQ_API_KEY
        self.api_base = "https://api.groq.com/openai/v1/chat/completions"

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        start = time.time()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                self.api_base,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": kwargs.get("model", self.model),
                    "messages": messages,
                    "temperature": kwargs.get("temperature", self.temperature),
                    "max_tokens": kwargs.get("max_tokens", self.max_tokens),
                },
            )
            resp.raise_for_status()
            data = resp.json()

        latency = int((time.time() - start) * 1000)
        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        metadata = {
            "latency_ms": latency,
            "tokens_input": usage.get("prompt_tokens", 0),
            "tokens_output": usage.get("completion_tokens", 0),
            "model": data.get("model", self.model),
        }
        return content, metadata

    def get_provider_name(self) -> str:
        return "groq"


class OpenAIProvider(AIProviderBase):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        super().__init__(model or settings.OPENAI_MODEL, temperature, max_tokens)
        self.api_key = settings.OPENAI_API_KEY

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        start = time.time()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": kwargs.get("model", self.model),
                    "messages": messages,
                    "temperature": kwargs.get("temperature", self.temperature),
                    "max_tokens": kwargs.get("max_tokens", self.max_tokens),
                },
            )
            resp.raise_for_status()
            data = resp.json()

        latency = int((time.time() - start) * 1000)
        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        metadata = {
            "latency_ms": latency,
            "tokens_input": usage.get("prompt_tokens", 0),
            "tokens_output": usage.get("completion_tokens", 0),
            "model": data.get("model", self.model),
        }
        return content, metadata

    def get_provider_name(self) -> str:
        return "openai"


class AnthropicProvider(AIProviderBase):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        super().__init__(model or settings.ANTHROPIC_MODEL, temperature, max_tokens)
        self.api_key = settings.ANTHROPIC_API_KEY

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        start = time.time()
        body = {
            "model": kwargs.get("model", self.model),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            body["system"] = system_prompt

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()

        latency = int((time.time() - start) * 1000)
        content = data["content"][0]["text"]
        metadata = {
            "latency_ms": latency,
            "tokens_input": data.get("usage", {}).get("input_tokens", 0),
            "tokens_output": data.get("usage", {}).get("output_tokens", 0),
            "model": data.get("model", self.model),
        }
        return content, metadata

    def get_provider_name(self) -> str:
        return "anthropic"


class GeminiProvider(AIProviderBase):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        super().__init__(model or settings.GEMINI_MODEL, temperature, max_tokens)
        self.api_key = settings.GEMINI_API_KEY

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        start = time.time()
        contents = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": system_prompt}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{kwargs.get('model', self.model)}:generateContent",
                params={"key": self.api_key},
                json={"contents": contents},
            )
            resp.raise_for_status()
            data = resp.json()

        latency = int((time.time() - start) * 1000)
        content = data["candidates"][0]["content"]["parts"][0]["text"]
        metadata = {
            "latency_ms": latency,
            "model": kwargs.get("model", self.model),
        }
        return content, metadata

    def get_provider_name(self) -> str:
        return "gemini"


class AzureProvider(AIProviderBase):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        super().__init__(model or settings.AZURE_OPENAI_DEPLOYMENT, temperature, max_tokens)
        self.api_key = settings.AZURE_OPENAI_KEY
        self.endpoint = settings.AZURE_OPENAI_ENDPOINT
        self.api_version = settings.AZURE_OPENAI_API_VERSION

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        start = time.time()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        url = f"{self.endpoint}/openai/deployments/{kwargs.get('model', self.model)}/chat/completions?api-version={self.api_version}"

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                url,
                headers={
                    "api-key": self.api_key,
                    "Content-Type": "application/json",
                },
                json={
                    "messages": messages,
                    "temperature": kwargs.get("temperature", self.temperature),
                    "max_tokens": kwargs.get("max_tokens", self.max_tokens),
                },
            )
            resp.raise_for_status()
            data = resp.json()

        latency = int((time.time() - start) * 1000)
        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        metadata = {
            "latency_ms": latency,
            "tokens_input": usage.get("prompt_tokens", 0),
            "tokens_output": usage.get("completion_tokens", 0),
            "model": kwargs.get("model", self.model),
        }
        return content, metadata

    def get_provider_name(self) -> str:
        return "azure"


class OllamaProvider(AIProviderBase):
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        super().__init__(model or settings.OLLAMA_MODEL, temperature, max_tokens)
        self.endpoint = settings.OLLAMA_ENDPOINT

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        start = time.time()
        body = {
            "model": kwargs.get("model", self.model),
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", self.temperature),
                "num_predict": kwargs.get("max_tokens", self.max_tokens),
            },
        }
        if system_prompt:
            body["system"] = system_prompt

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{self.endpoint}/api/generate",
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()

        latency = int((time.time() - start) * 1000)
        content = data.get("response", "")
        metadata = {
            "latency_ms": latency,
            "tokens_input": data.get("prompt_eval_count", 0),
            "tokens_output": data.get("eval_count", 0),
            "model": data.get("model", self.model),
        }
        return content, metadata

    def get_provider_name(self) -> str:
        return "ollama"


class MockProvider(AIProviderBase):
    def __init__(self, model: str = "mock", temperature: float = None, max_tokens: int = None):
        super().__init__(model, temperature, max_tokens)

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Tuple[str, Dict[str, Any]]:
        latency = 50
        metadata = {
            "latency_ms": latency,
            "tokens_input": len(prompt.split()),
            "tokens_output": 100,
            "model": "mock-v1",
        }
        return json.dumps({"mock": True, "message": "Mock provider response — configure a real API key"}), metadata

    def get_provider_name(self) -> str:
        return "mock"


class AIFactory:
    _providers = {
        "groq": GroqProvider,
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "gemini": GeminiProvider,
        "azure": AzureProvider,
        "ollama": OllamaProvider,
        "mock": MockProvider,
    }

    @classmethod
    def get_provider(cls, provider_name: str = None, **kwargs) -> AIProviderBase:
        name = provider_name or settings.AI_DEFAULT_PROVIDER
        provider_class = cls._providers.get(name)
        if not provider_class:
            raise ValueError(f"Unknown AI provider: {name}. Available: {list(cls._providers.keys())}")
        return provider_class(**kwargs)

    @classmethod
    def register_provider(cls, name: str, provider_class):
        cls._providers[name] = provider_class

    @classmethod
    def list_providers(cls) -> list:
        return list(cls._providers.keys())
