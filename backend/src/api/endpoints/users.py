# -*- coding: utf-8 -*-
"""
使用者管理 API 端點。
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from src.infrastructure.database import get_db
from src.domain.models.user import User, Role
from src.services.auth_service import hash_password
from src.api.security import require_user_manage, get_current_user

router = APIRouter()


# ==================== Schemas ====================

class UserCreate(BaseModel):
    """建立使用者 Schema"""
    username: str
    email: EmailStr
    password: str
    is_active: bool = True
    role_names: List[str] = []


class UserUpdate(BaseModel):
    """更新使用者 Schema"""
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None
    role_names: Optional[List[str]] = None


class UserResponse(BaseModel):
    """使用者回應 Schema"""
    id: int
    username: str
    email: str
    is_active: bool
    is_superuser: bool
    roles: List[str]

    model_config = {"from_attributes": True}

    @classmethod
    def from_user(cls, user: User) -> "UserResponse":
        return cls(
            id=user.id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            is_superuser=user.is_superuser,
            roles=[r.name for r in user.roles],
        )


# ==================== Endpoints ====================

@router.get("/", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user_manage),
):
    """
    取得使用者列表。
    
    需要權限：user:manage
    """
    users = db.query(User).offset(skip).limit(limit).all()
    return [UserResponse.from_user(u) for u in users]


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user_manage),
):
    """
    取得特定使用者資訊。
    
    需要權限：user:manage
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="使用者不存在")
    return UserResponse.from_user(user)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_in: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user_manage),
):
    """
    建立新使用者。
    
    需要權限：user:manage
    """
    # 檢查 username 是否已存在
    if db.query(User).filter(User.username == user_in.username).first():
        raise HTTPException(status_code=400, detail="使用者名稱已存在")
    
    # 檢查 email 是否已存在
    if db.query(User).filter(User.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="Email 已存在")
    
    # 取得角色
    roles = []
    if user_in.role_names:
        roles = db.query(Role).filter(Role.name.in_(user_in.role_names)).all()
        if len(roles) != len(user_in.role_names):
            raise HTTPException(status_code=400, detail="部分角色不存在")
    
    # 建立使用者
    user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hash_password(user_in.password),
        is_active=user_in.is_active,
        roles=roles,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return UserResponse.from_user(user)


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user_manage),
):
    """
    更新使用者資訊。
    
    需要權限：user:manage
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="使用者不存在")
    
    # 更新欄位
    if user_in.email is not None:
        # 檢查 email 是否已被其他使用者使用
        existing = db.query(User).filter(User.email == user_in.email, User.id != user_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email 已存在")
        user.email = user_in.email
    
    if user_in.is_active is not None:
        user.is_active = user_in.is_active
    
    if user_in.role_names is not None:
        roles = db.query(Role).filter(Role.name.in_(user_in.role_names)).all()
        if len(roles) != len(user_in.role_names):
            raise HTTPException(status_code=400, detail="部分角色不存在")
        user.roles = roles
    
    db.commit()
    db.refresh(user)
    
    return UserResponse.from_user(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user_manage),
):
    """
    刪除使用者。
    
    需要權限：user:manage
    注意：無法刪除自己的帳號或超級管理員
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="使用者不存在")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="無法刪除自己的帳號")
    
    if user.is_superuser:
        raise HTTPException(status_code=400, detail="無法刪除超級管理員帳號")
    
    db.delete(user)
    db.commit()
    
    return None
