import shutil
import os
import uuid
from typing import BinaryIO, Dict, Any, Optional
from pathlib import Path

from src.domain.interfaces import StorageRepository
from src.core.config import settings

class LocalStorageRepository(StorageRepository):
    """
    LocalStorageRepository implements StorageRepository using the local filesystem.
    """

    def __init__(self, base_dir: str = settings.UPLOAD_DIR):
        self.base_dir = Path(base_dir)
        self._ensure_base_dir()

    def _ensure_base_dir(self):
        """Ensure the storage directory exists."""
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(self, filename: str, file_obj: BinaryIO, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Save a file to the local storage.
        
        Generates a unique ID for the file to prevent name collisions.
        Returns the unique file_id (which is also the relative path or filename on disk).
        """
        # Generate a unique ID
        file_id = str(uuid.uuid4())
        # Preserve extension if present
        _, ext = os.path.splitext(filename)
        saved_filename = f"{file_id}{ext}"
        
        destination_path = self.base_dir / saved_filename
        
        try:
            with destination_path.open("wb") as buffer:
                shutil.copyfileobj(file_obj, buffer)
        except Exception as e:
            # In a real app, we might want to log this error or raise a custom Domain Exception
            raise IOError(f"Failed to save file locally: {e}")

        return saved_filename

    def get(self, file_id: str) -> BinaryIO:
        """
        Retrieve a file from local storage.
        """
        file_path = self.base_dir / file_id
        if not file_path.exists():
            raise FileNotFoundError(f"File with ID {file_id} not found.")
        
        return open(file_path, "rb")

    def delete(self, file_id: str) -> bool:
        """
        Delete a file from local storage.
        """
        file_path = self.base_dir / file_id
        if file_path.exists():
            try:
                os.remove(file_path)
                return True
            except OSError:
                return False
        return False
