# -*- coding: utf-8 -*-
import pytest
from pytest_bdd import given, when, then, scenarios
from fastapi.testclient import TestClient
from src.domain.interfaces import StorageRepository
from src.services.bootstrap_service import run_bootstrap
from src.services.jwt_service import create_access_token, TokenData

import os

# Load scenarios from the feature file
feature_file_path = os.path.join(os.path.dirname(__file__), "..", "features", "document_management.feature")
scenarios(feature_file_path)


@pytest.fixture
def authenticated_client(client: TestClient, session):
    """
    已認證的 TestClient。
    先執行 bootstrap 建立 admin 帳號，然後取得 token。
    """
    # 確保系統已初始化
    run_bootstrap(session)
    
    # 取得 admin 使用者並建立 token
    from src.domain.models.user import User
    admin = session.query(User).filter_by(username="admin").first()
    
    token_data = TokenData(
        user_id=admin.id,
        username=admin.username,
        is_superuser=admin.is_superuser,
    )
    access_token = create_access_token(token_data)
    
    # 設定 Authorization header
    client.headers["Authorization"] = f"Bearer {access_token}"
    return client


@pytest.fixture
def pdf_file_data():
    """
    準備測試用 PDF 檔案資料。
    """
    return {"filename": "test.pdf", "content": b"fake pdf content", "content_type": "application/pdf"}


@given("有一個有效的 PDF 檔案", target_fixture="pdf_file_data")
def valid_pdf_file(pdf_file_data):
    """
    BDD step: 有一個有效的 PDF 檔案
    """
    return pdf_file_data


@when("使用者上傳此檔案", target_fixture="api_response")
def user_uploads_file(authenticated_client: TestClient, pdf_file_data: dict):
    """
    BDD step: 使用者上傳此檔案 (已認證)
    """
    response = authenticated_client.post(
        "/documents/upload",
        files={"file": (pdf_file_data["filename"], pdf_file_data["content"], pdf_file_data["content_type"])}
    )
    return response


@then('系統應該呼叫 "StorageRepository.save" 介面方法')
def system_should_call_storage_save(api_response):
    """
    BDD step: 驗證 StorageRepository.save 被呼叫 (透過成功的 API 回應推斷)。
    """
    assert api_response.status_code == 200
    data = api_response.json()
    assert "id" in data
    assert "file_path" in data


@then("檔案的 Metadata 應該被儲存至 PostgreSQL")
def metadata_should_be_saved_to_db(session, pdf_file_data):
    """
    BDD step: 驗證文件 Metadata 已儲存至資料庫。
    """
    from src.domain.models.document import Document
    doc = session.query(Document).filter_by(filename=pdf_file_data["filename"]).first()
    assert doc is not None
    assert doc.mime_type == pdf_file_data["content_type"]
