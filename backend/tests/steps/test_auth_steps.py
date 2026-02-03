# -*- coding: utf-8 -*-
"""
BDD Step Definitions for authentication.feature
"""
import pytest
from pytest_bdd import given, when, then, scenarios
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.services.bootstrap_service import run_bootstrap

import os

# Load scenarios
feature_file_path = os.path.join(os.path.dirname(__file__), "..", "features", "authentication.feature")
scenarios(feature_file_path)


# ==================== Fixtures ====================

@pytest.fixture
def bootstrapped_session(session: Session):
    """已初始化的資料庫"""
    run_bootstrap(session)
    return session


# ==================== Scenario: 成功登入 ====================

@given("系統已初始化且有一個 admin 帳號", target_fixture="bootstrapped_db")
def system_initialized_with_admin(bootstrapped_session):
    """BDD step: 系統已初始化且有一個 admin 帳號"""
    return bootstrapped_session


@when("我使用正確的帳號密碼登入", target_fixture="login_response")
def login_with_correct_credentials(client: TestClient, bootstrapped_db):
    """BDD step: 使用正確帳密登入"""
    response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    return response


@then("我應該收到一個有效的 JWT Token")
def should_receive_valid_jwt(login_response):
    """BDD step: 驗證收到有效 JWT"""
    assert login_response.status_code == 200
    data = login_response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert len(data["access_token"]) > 20  # JWT 應該有一定長度


# ==================== Scenario: 登入失敗 ====================

@when("我使用錯誤的密碼登入", target_fixture="login_response")
def login_with_wrong_password(client: TestClient, bootstrapped_db):
    """BDD step: 使用錯誤密碼登入"""
    response = client.post(
        "/auth/login",
        data={"username": "admin", "password": "wrong_password"}
    )
    return response


@then("我應該收到 401 錯誤")
def should_receive_401(login_response):
    """BDD step: 驗證 401 錯誤"""
    assert login_response.status_code == 401


# ==================== Scenario: 受保護端點 ====================

@given("系統已初始化", target_fixture="bootstrapped_db")
def system_initialized(bootstrapped_session):
    """BDD step: 系統已初始化"""
    return bootstrapped_session


@when("我在沒有 Token 的情況下上傳文件", target_fixture="login_response")
def upload_without_token(client: TestClient, bootstrapped_db):
    """BDD step: 無 Token 上傳文件"""
    response = client.post(
        "/documents/upload",
        files={"file": ("test.pdf", b"content", "application/pdf")}
    )
    return response
