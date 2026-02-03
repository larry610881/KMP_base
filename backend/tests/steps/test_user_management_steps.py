# -*- coding: utf-8 -*-
"""
BDD Step Definitions for user_management.feature
"""
import pytest
from pytest_bdd import given, when, then, scenarios, parsers
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.services.bootstrap_service import run_bootstrap
from src.services.jwt_service import create_access_token, TokenData
from src.domain.models.user import User

import os

# Load scenarios
feature_file_path = os.path.join(os.path.dirname(__file__), "..", "features", "user_management.feature")
scenarios(feature_file_path)


# ==================== Fixtures ====================

@pytest.fixture
def bootstrapped_session_users(session: Session):
    """已初始化的資料庫"""
    run_bootstrap(session)
    return session


@pytest.fixture
def admin_client(client: TestClient, bootstrapped_session_users: Session):
    """已認證的 Admin Client"""
    admin = bootstrapped_session_users.query(User).filter_by(username="admin").first()
    token_data = TokenData(user_id=admin.id, username=admin.username, is_superuser=True)
    access_token = create_access_token(token_data)
    client.headers["Authorization"] = f"Bearer {access_token}"
    client.headers.pop("user_created_id", None) # 清除上一次測試的殘留影響
    return client


# ==================== Steps ====================

@given("我以超級管理員身份登入")
def logged_in_as_admin(admin_client):
    """BDD step"""
    return admin_client


@when(parsers.parse('我嘗試建立一個新使用者 "{username}"'), target_fixture="create_response")
def create_new_user(admin_client, username):
    """BDD step"""
    response = admin_client.post(
        "/users/",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "password123",
            "is_active": True,
            "role_names": []
        }
    )
    return response


@then(parsers.parse('使用者 "{username}" 應該被成功建立'))
def user_should_be_created(create_response, username, admin_client):
    """BDD step"""
    assert create_response.status_code == 201
    data = create_response.json()
    assert data["username"] == username
    # 儲存建立的 ID 供後續驗證
    admin_client.headers["user_created_id"] = str(data["id"])


@then(parsers.parse('我應該能在使用者列表中看到 "{username}"'))
def user_should_be_in_list(admin_client, username):
    """BDD step"""
    response = admin_client.get("/users/")
    assert response.status_code == 200
    users = response.json()
    assert any(u["username"] == username for u in users)


@given(parsers.parse('系統中存在一個使用者 "{username}"'), target_fixture="user_to_delete")
def ensure_user_exists(admin_client, username):
    """BDD step"""
    # Create user first
    response = admin_client.post(
        "/users/",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "password123"
        }
    )
    # If already exists (400), delete and recreate or just get id
    if response.status_code == 400:
        # Assuming existing for simplicity, fetch list to find id
        pass
    
    # Get user list tofind ID
    list_resp = admin_client.get("/users/")
    users = list_resp.json()
    target = next((u for u in users if u["username"] == username), None)
    return target


@when(parsers.parse('我刪除使用者 "{username}"'))
def delete_user(admin_client, username, user_to_delete):
    """BDD step"""
    assert user_to_delete is not None
    response = admin_client.delete(f"/users/{user_to_delete['id']}")
    assert response.status_code == 204


@then(parsers.parse('使用者 "{username}" 應該不再存在於列表中'))
def user_should_not_exist(admin_client, username):
    """BDD step"""
    response = admin_client.get("/users/")
    users = response.json()
    assert not any(u["username"] == username for u in users)


@given(parsers.parse('我以一般使用者 "{username}" 身份登入'), target_fixture="normal_client")
def logged_in_as_normal_user(client, bootstrapped_session_users, username):
    """BDD step"""
    from src.services.auth_service import hash_password
    # Create normal user directly in DB
    existing = bootstrapped_session_users.query(User).filter_by(username=username).first()
    if not existing:
        user = User(
            username=username,
            email=f"{username}@example.com",
            hashed_password=hash_password("password123"),
            is_active=True,
            is_superuser=False
        )
        bootstrapped_session_users.add(user)
        bootstrapped_session_users.commit()
        existing = user
    
    token_data = TokenData(user_id=existing.id, username=existing.username, is_superuser=False)
    access_token = create_access_token(token_data)
    client.headers["Authorization"] = f"Bearer {access_token}"
    return client


@when(parsers.parse('我以一般使用者身分嘗試建立一個新使用者 "{username}"'), target_fixture="forbidden_response")
def normal_user_create_attempt(normal_client, username):
    """BDD step"""
    response = normal_client.post(
        "/users/",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "password123"
        }
    )
    return response


@then("我應該收到 403 權限不足錯誤")
def receive_403(forbidden_response):
    """BDD step"""
    assert forbidden_response.status_code == 403
