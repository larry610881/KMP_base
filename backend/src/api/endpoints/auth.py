# -*- coding: utf-8 -*-
"""
認證 API 端點。
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from src.infrastructure.database import get_db
from src.domain.models.user import User
from src.services.auth_service import verify_password
from src.services.jwt_service import create_access_token, Token, TokenData
from src.api.security import get_current_user

router = APIRouter()


# ==================== Schemas ====================

class UserResponse(BaseModel):
    """使用者回應 Schema"""
    id: int
    username: str
    email: str
    is_active: bool
    is_superuser: bool
    roles: List[str]

    model_config = {"from_attributes": True}


class UserMeResponse(BaseModel):
    """目前使用者資訊"""
    id: int
    username: str
    email: str
    is_superuser: bool
    permissions: List[str]


# ==================== Endpoints ====================

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    使用者登入，回傳 JWT Token。
    
    - **username**: 使用者名稱
    - **password**: 密碼
    """
    user = db.query(User).filter(User.username == form_data.username).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="帳號或密碼錯誤",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="帳號或密碼錯誤",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="帳號已停用",
        )
    
    token_data = TokenData(
        user_id=user.id,
        username=user.username,
        is_superuser=user.is_superuser,
    )
    access_token = create_access_token(token_data)
    
    return Token(access_token=access_token)


@router.get("/me", response_model=UserMeResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    取得目前登入的使用者資訊。
    """
    # 收集使用者所有權限
    permissions = set()
    if current_user.is_superuser:
        permissions.add("*")  # SuperUser 有所有權限
    else:
        for role in current_user.roles:
            for perm in role.permissions:
                permissions.add(perm.name)
    
    return UserMeResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        is_superuser=current_user.is_superuser,
        permissions=sorted(list(permissions)),
    )
