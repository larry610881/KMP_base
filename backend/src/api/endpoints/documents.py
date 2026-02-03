# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, UploadFile, File
from src.services.document_service import DocumentService
from src.api.dependencies import get_document_service
from src.api.security import require_doc_create, get_current_user
from src.domain.models.user import User

router = APIRouter()


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(require_doc_create),
):
    """
    接收檔案上傳並儲存。
    
    需要權限：doc:create
    """
    doc = service.upload_document(file)
    return {
        "id": doc.id,
        "filename": doc.filename,
        "file_path": doc.file_path,
        "uploaded_by": current_user.username,
        "message": "Upload successful",
    }


@router.get("/")
def list_documents(
    skip: int = 0,
    limit: int = 100,
    service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user),  # Authenticated users can list
):
    """
    取得文件列表 endpoint。
    """
    docs = service.get_documents(skip=skip, limit=limit)
    return docs
