# -*- coding: utf-8 -*-
"""
BDD Step Definitions for system_bootstrap.feature
"""
import pytest
from pytest_bdd import given, when, then, scenarios, parsers
from sqlalchemy.orm import Session

from src.services.bootstrap_service import BootstrapService, run_bootstrap
from src.domain.models.user import User, Role, Permission

import os

# Load scenarios from the feature file
feature_file_path = os.path.join(os.path.dirname(__file__), "..", "features", "system_bootstrap.feature")
scenarios(feature_file_path)


# ==================== Scenario: 系統初始化 ====================

@given("資料庫是空的", target_fixture="empty_db")
def empty_database(session: Session):
    """
    BDD step: 資料庫是空的
    確保測試開始時資料庫中沒有使用者、角色或權限。
    """
    # conftest.py 已確保每次測試都有全新的 in-memory DB
    assert session.query(User).count() == 0
    assert session.query(Role).count() == 0
    assert session.query(Permission).count() == 0
    return session


@when("應用程式啟動時", target_fixture="bootstrap_result")
def application_starts(empty_db: Session):
    """
    BDD step: 應用程式啟動時
    執行系統初始化。
    """
    result = run_bootstrap(empty_db)
    return result


@then("應該存在一個預設擁有完整權限的超級管理員帳號")
def superadmin_exists(empty_db: Session, bootstrap_result: dict):
    """
    BDD step: 驗證超級管理員帳號存在。
    """
    admin = empty_db.query(User).filter_by(username="admin").first()
    assert admin is not None, "超級管理員帳號應該存在"
    assert admin.is_superuser is True, "帳號應該標記為超級管理員"
    assert admin.is_active is True, "帳號應該是啟用狀態"
    
    # 驗證 SuperAdmin 角色存在且關聯到使用者
    assert admin.has_role("SuperAdmin"), "管理員應該擁有 SuperAdmin 角色"
    
    # 驗證有完整權限
    assert admin.has_permission("doc:create"), "管理員應該擁有 doc:create 權限"
    assert admin.has_permission("system:admin"), "管理員應該擁有 system:admin 權限"


# ==================== Scenario: 動態權限指派 ====================

@pytest.fixture
def initialized_db(session: Session):
    """
    已初始化的資料庫 fixture。
    """
    run_bootstrap(session)
    return session


@given("我以超級管理員身份登入", target_fixture="admin_user")
def logged_in_as_superadmin(initialized_db: Session):
    """
    BDD step: 以超級管理員身份登入
    """
    admin = initialized_db.query(User).filter_by(username="admin").first()
    assert admin is not None, "超級管理員應該存在"
    return admin


@when(parsers.parse('我建立一個新角色 "{role_name}" 並賦予 "{permission_name}" 權限'), target_fixture="new_role")
def create_role_with_permission(initialized_db: Session, admin_user: User, role_name: str, permission_name: str):
    """
    BDD step: 建立新角色並賦予權限
    """
    # 確認有權限執行此操作
    assert admin_user.has_permission("role:manage"), "需要 role:manage 權限"
    
    # 取得權限
    permission = initialized_db.query(Permission).filter_by(name=permission_name).first()
    assert permission is not None, f"權限 {permission_name} 應該存在"
    
    # 建立角色
    new_role = Role(
        name=role_name,
        description=f"測試用角色: {role_name}",
        permissions=[permission]
    )
    initialized_db.add(new_role)
    initialized_db.commit()
    initialized_db.refresh(new_role)
    
    return new_role


@then(parsers.parse('擁有 "{role_name}" 角色的使用者應該被允許上傳文件'))
def user_with_role_can_upload(initialized_db: Session, new_role: Role, role_name: str):
    """
    BDD step: 驗證擁有特定角色的使用者可以上傳文件
    """
    from src.services.auth_service import hash_password
    
    # 建立測試使用者並賦予角色
    test_user = User(
        username="test_editor",
        email="editor@test.local",
        hashed_password=hash_password("test123"),
        roles=[new_role]
    )
    initialized_db.add(test_user)
    initialized_db.commit()
    initialized_db.refresh(test_user)
    
    # 驗證使用者擁有角色
    assert test_user.has_role(role_name), f"使用者應該擁有 {role_name} 角色"
    
    # 驗證使用者擁有上傳文件權限 (doc:create)
    assert test_user.has_permission("doc:create"), "使用者應該被允許上傳文件"
