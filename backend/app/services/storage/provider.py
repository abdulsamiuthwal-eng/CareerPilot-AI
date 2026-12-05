"""
Enterprise file storage service supporting multiple providers.
Local (dev), AWS S3, Google Cloud Storage, Azure Blob Storage, MinIO.
"""

import os
import shutil
import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, BinaryIO, Tuple
from abc import ABC, abstractmethod
from pathlib import Path

from app.core.config import settings


STORAGE_BASE = Path("storage")
UPLOAD_DIR = STORAGE_BASE / "uploads"
TEMP_DIR = STORAGE_BASE / "temp"
THUMBNAIL_DIR = STORAGE_BASE / "thumbnails"


class StorageProvider(ABC):
    @abstractmethod
    async def save(self, file_path: str, content: bytes) -> str:
        pass

    @abstractmethod
    async def read(self, file_path: str) -> bytes:
        pass

    @abstractmethod
    async def delete(self, file_path: str) -> bool:
        pass

    @abstractmethod
    async def get_url(self, file_path: str, expires_in: int = 3600) -> str:
        pass

    @abstractmethod
    async def exists(self, file_path: str) -> bool:
        pass


class LocalStorageProvider(StorageProvider):
    async def save(self, file_path: str, content: bytes) -> str:
        full_path = Path(file_path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_bytes(content)
        return str(full_path)

    async def read(self, file_path: str) -> bytes:
        return Path(file_path).read_bytes()

    async def delete(self, file_path: str) -> bool:
        path = Path(file_path)
        if path.exists():
            path.unlink()
            return True
        return False

    async def get_url(self, file_path: str, expires_in: int = 3600) -> str:
        return f"/api/v1/resume/download/{Path(file_path).name}"

    async def exists(self, file_path: str) -> bool:
        return Path(file_path).exists()


class S3StorageProvider(StorageProvider):
    def __init__(self):
        self.bucket = os.getenv("AWS_S3_BUCKET", "careerpilot-resumes")

    async def save(self, file_path: str, content: bytes) -> str:
        try:
            import boto3
            s3 = boto3.client("s3")
            s3.put_object(Bucket=self.bucket, Key=file_path, Body=content)
            return f"s3://{self.bucket}/{file_path}"
        except ImportError:
            raise ImportError("boto3 is required for S3 storage")

    async def read(self, file_path: str) -> bytes:
        import boto3
        s3 = boto3.client("s3")
        response = s3.get_object(Bucket=self.bucket, Key=file_path)
        return response["Body"].read()

    async def delete(self, file_path: str) -> bool:
        import boto3
        s3 = boto3.client("s3")
        s3.delete_object(Bucket=self.bucket, Key=file_path)
        return True

    async def get_url(self, file_path: str, expires_in: int = 3600) -> str:
        import boto3
        s3 = boto3.client("s3")
        return s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": file_path},
            ExpiresIn=expires_in,
        )

    async def exists(self, file_path: str) -> bool:
        import boto3
        s3 = boto3.client("s3")
        try:
            s3.head_object(Bucket=self.bucket, Key=file_path)
            return True
        except Exception:
            return False


class GCSStorageProvider(StorageProvider):
    async def save(self, file_path: str, content: bytes) -> str:
        raise NotImplementedError("GCS storage not yet configured")

    async def read(self, file_path: str) -> bytes:
        raise NotImplementedError("GCS storage not yet configured")

    async def delete(self, file_path: str) -> bool:
        raise NotImplementedError("GCS storage not yet configured")

    async def get_url(self, file_path: str, expires_in: int = 3600) -> str:
        raise NotImplementedError("GCS storage not yet configured")

    async def exists(self, file_path: str) -> bool:
        raise NotImplementedError("GCS storage not yet configured")


class AzureStorageProvider(StorageProvider):
    async def save(self, file_path: str, content: bytes) -> str:
        raise NotImplementedError("Azure storage not yet configured")

    async def read(self, file_path: str) -> bytes:
        raise NotImplementedError("Azure storage not yet configured")

    async def delete(self, file_path: str) -> bool:
        raise NotImplementedError("Azure storage not yet configured")

    async def get_url(self, file_path: str, expires_in: int = 3600) -> str:
        raise NotImplementedError("Azure storage not yet configured")

    async def exists(self, file_path: str) -> bool:
        raise NotImplementedError("Azure storage not yet configured")


def get_storage_provider(provider_name: str = "local") -> StorageProvider:
    providers = {
        "local": LocalStorageProvider(),
        "aws_s3": S3StorageProvider(),
        "gcs": GCSStorageProvider(),
        "azure": AzureStorageProvider(),
    }
    return providers.get(provider_name, LocalStorageProvider())


class FileManager:
    def __init__(self, provider: Optional[StorageProvider] = None):
        self.provider = provider or LocalStorageProvider()

    def generate_stored_filename(self, original_filename: str) -> Tuple[str, str]:
        ext = Path(original_filename).suffix.lower()
        unique_id = uuid.uuid4().hex
        stored_name = f"{unique_id}{ext}"
        date_path = datetime.now(timezone.utc).strftime("%Y/%m/%d")
        relative_path = f"resumes/{date_path}/{stored_name}"
        return relative_path, stored_name

    def compute_file_hash(self, content: bytes) -> str:
        return hashlib.sha256(content).hexdigest()

    async def save_file(
        self, content: bytes, original_filename: str
    ) -> Tuple[str, str, str, int]:
        relative_path, stored_name = self.generate_stored_filename(original_filename)
        file_hash = self.compute_file_hash(content)
        file_size = len(content)

        full_path = str(STORAGE_BASE / relative_path)
        await self.provider.save(full_path, content)

        return relative_path, stored_name, file_hash, file_size

    async def read_file(self, file_path: str) -> bytes:
        return await self.provider.read(file_path)

    async def delete_file(self, file_path: str) -> bool:
        return await self.provider.delete(file_path)

    async def get_file_url(self, file_path: str, expires_in: int = 3600) -> str:
        return await self.provider.get_url(file_path, expires_in)


file_manager = FileManager()
