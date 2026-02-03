from fastapi import Depends
from sqlalchemy.orm import Session
from src.infrastructure.database import get_db
from src.domain.interfaces import StorageRepository
from src.infrastructure.storage.local_storage import LocalStorageRepository
from src.services.document_service import DocumentService

# Singleton instance of StorageRepository (or per-request if stateful)
# For LocalStorage, singleton is fine as it just holds base_path
_storage_repo_instance = LocalStorageRepository()

def get_storage_repo() -> StorageRepository:
    return _storage_repo_instance

def get_document_service(
    db: Session = Depends(get_db),
    storage_repo: StorageRepository = Depends(get_storage_repo)
) -> DocumentService:
    return DocumentService(db, storage_repo)
