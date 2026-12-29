"""Routes CRUD pour les catégories de produits."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.databases import get_mongo_db
from app.core.security import require_admin
from app.models.schemas import CategorieCreate, CategorieUpdate
from app.routes.auth import _next_code

router = APIRouter(prefix="/api/categories", tags=["Catégories"])


@router.get("")
def list_categories():
    return list(get_mongo_db().categories.find({}, {"_id": 0}).sort("code", 1))


@router.post("", status_code=status.HTTP_201_CREATED)
def create_categorie(payload: CategorieCreate, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    if db.categories.find_one({"nom": payload.nom.strip()}):
        raise HTTPException(status_code=400, detail="Cette catégorie existe déjà.")
    doc = {
        "code": _next_code(db.categories, "CAT"),
        "nom": payload.nom.strip(),
        "description": payload.description.strip(),
    }
    db.categories.insert_one(doc)
    doc.pop("_id", None)
    return doc


@router.put("/{code}")
def update_categorie(code: str, payload: CategorieUpdate, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    updates = {k: v.strip() for k, v in payload.model_dump(exclude_none=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail="Aucun champ à modifier.")
    res = db.categories.update_one({"code": code}, {"$set": updates})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Catégorie introuvable.")
    return db.categories.find_one({"code": code}, {"_id": 0})


@router.delete("/{code}")
def delete_categorie(code: str, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    res = db.categories.delete_one({"code": code})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Catégorie introuvable.")
    return {"message": f"Catégorie {code} supprimée."}