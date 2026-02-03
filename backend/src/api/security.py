# -*- coding: utf-8 -*-
"""
安全相關 Dependencies：Token 驗證、權限檢查。
"""
from typing import List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from src.infrastructure.database import get_db
from src.domain.models.user import User
from src.services.jwt_service import decode_access_token, TokenData

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    解析 JWT Token 並取得目前使用者。
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="無效的認證憑證",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token_data = decode_access_token(token)
    if token_data is None:
        raise credentials_exception

    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="帳號已停用",
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    確保使用者是活躍狀態。
    """
    return current_user


def require_permissions(*permissions: str):
    """
    權限檢查 Dependency Factory。
    
    使用方式:
        @router.post("/")
        def create_item(user: User = Depends(require_permissions("item:create"))):
            ...
    """
    async def permission_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        # 超級管理員有所有權限
        if current_user.is_superuser:
            return current_user

        # 檢查是否擁有所需權限
        missing = [p for p in permissions if not current_user.has_permission(p)]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"缺少權限: {', '.join(missing)}",
            )

        return current_user

    return permission_checker


# 便捷的權限 dependencies
require_doc_create = require_permissions("doc:create")
require_doc_read = require_permissions("doc:read")
require_doc_update = require_permissions("doc:update")
require_doc_delete = require_permissions("doc:delete")
require_user_manage = require_permissions("user:manage")
require_role_manage = require_permissions("role:manage")
require_system_admin = require_permissions("system:admin")
