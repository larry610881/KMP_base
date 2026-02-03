from sqlalchemy.orm import Session
from fastapi import UploadFile
from src.domain.interfaces import StorageRepository
from src.domain.models.document import Document
import shutil

class DocumentService:
    def __init__(self, db: Session, storage_repo: StorageRepository):
        self.db = db
        self.storage_repo = storage_repo

    def upload_document(self, file: UploadFile) -> Document:
        """
        Uploads a file to storage and saves its metadata to the database.
        """
        # Save to storage (Disk/S3)
        # file.file is a SpooledTemporaryFile, which behaves like a binary file
        stored_file_id = self.storage_repo.save(
            filename=file.filename,
            file_obj=file.file
        )

        # Create DB record
        doc = Document(
            filename=file.filename,
            file_path=stored_file_id,
            mime_type=file.content_type,
            size=file.size, # Note: size might be None if chunked, for now assuming provided or we read it
            metadata_info={} # Could extract metadata here
        )
        
        # If size is None (sometimes happens with UploadFile), we might want to get it from file object cursor if possible, 
        # but for now let's rely on what FastAPI gives or Update after save.
        
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def get_documents(self, skip: int = 0, limit: int = 100):
        """
        Retrieves a list of documents.
        """
        return self.db.query(Document).offset(skip).limit(limit).all()
