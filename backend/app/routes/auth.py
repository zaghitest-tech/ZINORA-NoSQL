"""Routes d'authentification et de profil utilisateur."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.databases import get_mongo_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.models.schemas import (
    LoginRequest,
    PreferencesUpdate,
    ProfileUpdate,
    RegisterRequest,
)
from app.services import neo4j_sync

router = APIRouter(prefix="/api/auth", tags=["Authentification"])


def _next_code(collection, prefix: str) -> str:
    nums = []
    for doc in collection.find({"code": {"$regex": f"^{prefix}-"}}, {"code": 1}):
        parts = doc["code"].split("-")
        if len(parts) == 2 and parts[1].isdigit():
            nums.append(int(parts[1]))
    nxt = max(nums, default=0) + 1
    return f"{prefix}-{nxt:03d}"


def _public_user(user: dict) -> dict:
    return {k: v for k, v in user.items() if k not in ("_id", "mot_de_passe_hash")}


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    db = get_mongo_db()
    email = payload.email.lower().strip()
    if db.utilisateurs.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé.")

    user = {
        "code": _next_code(db.utilisateurs, "CLI"),
        "nom": payload.nom.strip(),
        "prenom": payload.prenom.strip(),
        "email": email,
        "mot_de_passe_hash": hash_password(payload.mot_de_passe),
        "role": "cliente",
        "ville": payload.ville.strip(),
        "preferences": {"styles": [], "couleurs": [], "matieres": [], "budget_max": 500},
        "favoris": [],
        "date_inscription": datetime.now(timezone.utc),
    }
    db.utilisateurs.insert_one(user)
    neo4j_sync.sync_client(user)

    token = create_access_token(user["code"], user["role"])
    return {"access_token": token, "token_type": "bearer", "user": _public_user(user)}


@router.post("/login")
def login(payload: LoginRequest):
    db = get_mongo_db()
    user = db.utilisateurs.find_one({"email": payload.email.lower().strip()})
    if not user or not verify_password(payload.mot_de_passe, user.get("mot_de_passe_hash", "")):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect.")

    token = create_access_token(user["code"], user["role"])
    return {"access_token": token, "token_type": "bearer", "user": _public_user(user)}


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return user


@router.put("/profile")
def update_profile(payload: ProfileUpdate, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    updates = {k: v.strip() for k, v in payload.model_dump(exclude_none=True).items()}
    if updates:
        db.utilisateurs.update_one({"code": user["code"]}, {"$set": updates})
    updated = db.utilisateurs.find_one({"code": user["code"]}, {"_id": 0, "mot_de_passe_hash": 0})
    if updated.get("role") == "cliente":
        neo4j_sync.sync_client(updated)
    return updated


@router.put("/preferences")
def update_preferences(payload: PreferencesUpdate, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    prefs = payload.model_dump()
    db.utilisateurs.update_one({"code": user["code"]}, {"$set": {"preferences": prefs}})
    updated = db.utilisateurs.find_one({"code": user["code"]}, {"_id": 0, "mot_de_passe_hash": 0})
    if updated.get("role") == "cliente":
        neo4j_sync.sync_client(updated)
    return updated