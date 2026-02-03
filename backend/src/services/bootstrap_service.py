# -*- coding: utf-8 -*-
"""
系統初始化服務：負責系統啟動時的初始化邏輯。
"""
from sqlalchemy.orm import Session
from src.domain.models.user import User, Role, Permission


# 預設權限列表
DEFAULT_PERMISSIONS = [
    ("doc:create", "建立文件"),
    ("doc:read", "讀取文件"),
    ("doc:update", "更新文件"),
    ("doc:delete", "刪除文件"),
    ("user:read", "讀取使用者"),
    ("user:manage", "管理使用者"),
    ("role:manage", "管理角色"),
    ("system:admin", "系統管理"),
]


class BootstrapService:
    """
    系統引導服務。
    負責在系統首次啟動時初始化必要的資源（權限、角色、超級管理員）。
    """

    def __init__(self, db: Session):
        self.db = db

    def initialize_system(self, admin_password: str = "admin123") -> dict:
        """
        執行系統初始化。
        
        - 建立預設權限
        - 建立 SuperAdmin 角色（包含所有權限）
        - 建立超級管理員帳號

        Args:
            admin_password: 超級管理員密碼（實際使用時應從環境變數讀取）

        Returns:
            dict: 初始化結果摘要
        """
        result = {
            "permissions_created": 0,
            "roles_created": 0,
            "superadmin_created": False,
        }

        # 1. 建立預設權限
        for perm_name, perm_desc in DEFAULT_PERMISSIONS:
            existing = self.db.query(Permission).filter_by(name=perm_name).first()
            if not existing:
                permission = Permission(name=perm_name, description=perm_desc)
                self.db.add(permission)
                result["permissions_created"] += 1

        self.db.flush()  # 確保 permission IDs 可用

        # 2. 建立 SuperAdmin 角色
        superadmin_role = self.db.query(Role).filter_by(name="SuperAdmin").first()
        if not superadmin_role:
            all_permissions = self.db.query(Permission).all()
            superadmin_role = Role(
                name="SuperAdmin",
                description="擁有完整權限的超級管理員角色",
                is_system=True,
                permissions=all_permissions,
            )
            self.db.add(superadmin_role)
            result["roles_created"] += 1
            self.db.flush()

        # 3. 建立超級管理員帳號
        superadmin = self.db.query(User).filter_by(username="admin").first()
        if not superadmin:
            from src.services.auth_service import hash_password
            
            superadmin = User(
                username="admin",
                email="admin@system.local",
                hashed_password=hash_password(admin_password),
                is_active=True,
                is_superuser=True,
                roles=[superadmin_role],
            )
            self.db.add(superadmin)
            result["superadmin_created"] = True

        self.db.commit()
        return result

    def is_initialized(self) -> bool:
        """
        檢查系統是否已經初始化。
        """
        return self.db.query(User).filter_by(username="admin").first() is not None


def run_bootstrap(db: Session) -> dict:
    """
    執行系統引導的便捷函式。
    """
    service = BootstrapService(db)
    if not service.is_initialized():
        return service.initialize_system()
    return {"message": "System already initialized"}
