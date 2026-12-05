"""
OAuth2 provider implementations for social login.
Each provider follows the same interface for extensibility.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict
import httpx

from app.core.config import settings


class OAuthProvider(ABC):
    """Base class for OAuth providers."""

    @abstractmethod
    async def get_access_token(self, code: str, redirect_uri: str) -> str:
        pass

    @abstractmethod
    async def get_user_info(self, access_token: str) -> Dict:
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass


class GoogleOAuthProvider(OAuthProvider):
    @property
    def provider_name(self) -> str:
        return "google"

    async def get_access_token(self, code: str, redirect_uri: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": redirect_uri,
                },
            )
            response.raise_for_status()
            return response.json()["access_token"]

    async def get_user_info(self, access_token: str) -> Dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            response.raise_for_status()
            data = response.json()
            return {
                "provider_user_id": data["id"],
                "email": data.get("email"),
                "full_name": data.get("name"),
                "avatar_url": data.get("picture"),
            }


class GitHubOAuthProvider(OAuthProvider):
    @property
    def provider_name(self) -> str:
        return "github"

    async def get_access_token(self, code: str, redirect_uri: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": settings.GITHUB_CLIENT_ID,
                    "client_secret": settings.GITHUB_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": redirect_uri,
                },
            )
            response.raise_for_status()
            return response.json()["access_token"]

    async def get_user_info(self, access_token: str) -> Dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.github.com/user",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/vnd.github.v3+json",
                },
            )
            response.raise_for_status()
            data = response.json()
            return {
                "provider_user_id": str(data["id"]),
                "email": data.get("email"),
                "full_name": data.get("name") or data.get("login"),
                "avatar_url": data.get("avatar_url"),
            }


class LinkedInOAuthProvider(OAuthProvider):
    @property
    def provider_name(self) -> str:
        return "linkedin"

    async def get_access_token(self, code: str, redirect_uri: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://www.linkedin.com/oauth/v2/accessToken",
                data={
                    "client_id": settings.LINKEDIN_CLIENT_ID,
                    "client_secret": settings.LINKEDIN_CLIENT_SECRET,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": redirect_uri,
                },
            )
            response.raise_for_status()
            return response.json()["access_token"]

    async def get_user_info(self, access_token: str) -> Dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.linkedin.com/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            response.raise_for_status()
            data = response.json()
            return {
                "provider_user_id": data["sub"],
                "email": data.get("email"),
                "full_name": data.get("name"),
                "avatar_url": data.get("picture"),
            }


class MicrosoftOAuthProvider(OAuthProvider):
    @property
    def provider_name(self) -> str:
        return "microsoft"

    async def get_access_token(self, code: str, redirect_uri: str) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://login.microsoftonline.com/common/oauth2/v2.0/token",
                data={
                    "client_id": settings.MICROSOFT_CLIENT_ID,
                    "client_secret": settings.MICROSOFT_CLIENT_SECRET,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": redirect_uri,
                },
            )
            response.raise_for_status()
            return response.json()["access_token"]

    async def get_user_info(self, access_token: str) -> Dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://graph.microsoft.com/v1.0/me",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            response.raise_for_status()
            data = response.json()
            return {
                "provider_user_id": data["id"],
                "email": data.get("mail") or data.get("userPrincipalName"),
                "full_name": data.get("displayName"),
                "avatar_url": None,
            }


def get_oauth_provider(provider_name: str) -> OAuthProvider:
    providers = {
        "google": GoogleOAuthProvider(),
        "github": GitHubOAuthProvider(),
        "linkedin": LinkedInOAuthProvider(),
        "microsoft": MicrosoftOAuthProvider(),
    }
    provider = providers.get(provider_name)
    if not provider:
        raise ValueError(f"Unsupported OAuth provider: {provider_name}")
    return provider
