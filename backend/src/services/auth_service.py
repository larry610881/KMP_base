# -*- coding: utf-8 -*-
"""
認證相關服務：密碼雜湊、驗證等。
"""
import hashlib
import secrets


def hash_password(password: str) -> str:
    """
    使用 SHA-256 雜湊密碼。
    
    注意：生產環境應使用 bcrypt 或 argon2。
    這裡為了簡化依賴使用基本的 SHA-256 + salt。
    """
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return f"{salt}${hashed}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    驗證密碼。
    """
    try:
        salt, stored_hash = hashed_password.split("$")
        computed_hash = hashlib.sha256(f"{salt}{plain_password}".encode()).hexdigest()
        return computed_hash == stored_hash
    except ValueError:
        return False
