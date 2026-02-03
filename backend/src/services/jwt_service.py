# -*- coding: utf-8 -*-
"""
JWT Token 服務：生成與驗證 JWT。
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from pydantic import BaseModel

from src.core.config import settings


class TokenData(BaseModel):
    """JWT Token 內容"""
    user_id: int
    username: str
    is_superuser: bool = False


class Token(BaseModel):
    """API 回傳的 Token 結構"""
    access_token: str
    token_type: str = "bearer"


def create_access_token(data: TokenData, expires_delta: Optional[timedelta] = None) -> str:
    """
    建立 JWT access token。
    
    Args:
        data: Token 內容
        expires_delta: 自訂過期時間，預設使用 settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    Returns:
        str: JWT token string
    """
    to_encode = data.model_dump()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[TokenData]:
    """
    解碼並驗證 JWT token。
    
    Args:
        token: JWT token string
    
    Returns:
        TokenData if valid, None if invalid/expired
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return TokenData(
            user_id=payload.get("user_id"),
            username=payload.get("username"),
            is_superuser=payload.get("is_superuser", False),
        )
    except JWTError:
        return None
