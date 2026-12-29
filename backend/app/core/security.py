"""Sécurité ZINORA : hachage scrypt, tokens JWT et dépendances FastAPI."""

import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core import config
from app.core.databases import get_mongo_db

bearer_scheme = HTTPBearer()


def hash_password(password: str) -> str:
    """Hache un mot de passe avec scrypt + sel aléatoire (compatible avec seed_mongodb.py)."""
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Vérifie un mot de passe contre son hash scrypt en temps constant."""
    try:
        algo, salt_hex, digest_hex = stored_hash.split("$")
        if algo != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
        return hmac.compare_digest(actual.hex(), digest_hex)
    except Exception:
        return False


def create_access_token(user_code: str, role: str) -> str:
    """Génère un token JWT signé contenant le code utilisateur et son rôle."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": user_code, "role": role, "exp": expire}
    return jwt.encode(payload, config.SECRET_KEY, algorithm=config.ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
    """Dépendance FastAPI : vérifie le token JWT et retourne l'utilisateur MongoDB."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        user_code = payload.get("sub")
        if not user_code:
            raise ValueError("Missing subject")
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré.",
        )

    user = get_mongo_db().utilisateurs.find_one(
        {"code": user_code},
        {"_id": 0, "mot_de_passe_hash": 0},
    )
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Utilisateur introuvable.")
    return user


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """Dépendance FastAPI : réserve l'accès à l'administrateur."""
    if user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Accès réservé à l'administrateur.")
    return user