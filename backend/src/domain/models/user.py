# -*- coding: utf-8 -*-
"""
RBAC 模型: User, Role, Permission 及其關聯表。
採用多對多關聯設計，支援動態權限指派。
"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship

from src.infrastructure.database import Base


# 關聯表: User <-> Role (多對多)
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)

# 關聯表: Role <-> Permission (多對多)
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
)


class Permission(Base):
    """
    權限模型。
    定義系統中的細粒度權限，例如 'doc:create', 'doc:read', 'user:manage'。
    """
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True, comment="權限識別碼，例如 doc:create")
    description = Column(String(255), nullable=True, comment="權限說明")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 反向關聯
    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")

    def __repr__(self):
        return f"<Permission(name='{self.name}')>"


class Role(Base):
    """
    角色模型。
    角色是一組權限的集合，例如 'SuperAdmin', 'Editor', 'Viewer'。
    """
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True, comment="角色名稱")
    description = Column(String(255), nullable=True, comment="角色說明")
    is_system = Column(Boolean, default=False, comment="是否為系統預設角色 (不可刪除)")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # 關聯
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles", lazy="selectin")
    users = relationship("User", secondary=user_roles, back_populates="roles")

    def __repr__(self):
        return f"<Role(name='{self.name}')>"

    def has_permission(self, permission_name: str) -> bool:
        """
        檢查此角色是否擁有指定權限。
        """
        return any(p.name == permission_name for p in self.permissions)


class User(Base):
    """
    使用者模型。
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False, comment="超級管理員標記，擁有完整權限")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # 關聯
    roles = relationship("Role", secondary=user_roles, back_populates="users", lazy="selectin")

    def __repr__(self):
        return f"<User(username='{self.username}')>"

    def has_permission(self, permission_name: str) -> bool:
        """
        檢查使用者是否擁有指定權限 (透過任一角色)。
        超級管理員自動擁有所有權限。
        """
        if self.is_superuser:
            return True
        return any(role.has_permission(permission_name) for role in self.roles)

    def has_role(self, role_name: str) -> bool:
        """
        檢查使用者是否擁有指定角色。
        """
        return any(r.name == role_name for r in self.roles)
