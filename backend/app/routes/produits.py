"""Routes catalogue public et CRUD produits (admin)."""

import re
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.databases import get_mongo_db, get_neo4j_session
from app.core.security import require_admin
from app.models.schemas import ProduitCreate, ProduitUpdate
from app.routes.auth import _next_code
from app.services import neo4j_sync

router = APIRouter(prefix="/api/produits", tags=["Produits"])


@router.get("")
def list_produits(
    q: Optional[str] = Query(default=None, description="Recherche par nom ou description"),
    categorie: Optional[str] = None,
    couleur: Optional[str] = None,
    style: Optional[str] = None,
    occasion: Optional[str] = None,
    prix_min: Optional[float] = None,
    prix_max: Optional[float] = None,
):
    db = get_mongo_db()
    filt = {}
    if q:
        safe = re.escape(q.strip())
        filt["$or"] = [
            {"nom": {"$regex": safe, "$options": "i"}},
            {"description": {"$regex": safe, "$options": "i"}},
        ]
    if categorie:
        filt["categorie"] = categorie
    if couleur:
        filt["caracteristiques.couleur"] = couleur
    if style:
        filt["caracteristiques.style"] = style
    if occasion:
        filt["occasions"] = occasion
    if prix_min is not None or prix_max is not None:
        price_cond = {}
        if prix_min is not None:
            price_cond["$gte"] = prix_min
        if prix_max is not None:
            price_cond["$lte"] = prix_max
        filt["prix"] = price_cond

    return list(db.produits.find(filt, {"_id": 0}).sort("code", 1))


@router.get("/{code}")
def get_produit(code: str):
    db = get_mongo_db()
    prod = db.produits.find_one({"code": code}, {"_id": 0})
    if not prod:
        raise HTTPException(status_code=404, detail="Produit introuvable.")

    avis = list(
        db.avis.find({"produit_code": code, "statut": "Approuve"}, {"_id": 0}).sort("date_avis", -1)
    )
    assortis = []
    try:
        with get_neo4j_session() as session:
            rows = session.run(
                """
                MATCH (:Produit {code: $code})-[r:ASSORTI_A]-(a:Produit)
                RETURN a.code AS code, r.score AS score, r.raison AS raison
                ORDER BY r.score DESC
                LIMIT 6
                """,
                code=code,
            )
            for row in rows:
                p_doc = db.produits.find_one({"code": row["code"]}, {"_id": 0})
                if p_doc:
                    p_doc["score_assortiment"] = row["score"]
                    p_doc["raison_assortiment"] = row["raison"]
                    assortis.append(p_doc)
    except Exception as exc:
        print(f"[Neo4j WARN] Impossible de charger ASSORTI_A pour {code}: {exc}")

    return {"produit": prod, "avis": avis, "assortis": assortis}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_produit(payload: ProduitCreate, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    doc = payload.model_dump()
    doc["code"] = _next_code(db.produits, "PROD")
    db.produits.insert_one(doc)
    neo4j_sync.sync_produit(doc)
    doc.pop("_id", None)
    return doc


@router.put("/{code}")
def update_produit(code: str, payload: ProduitUpdate, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="Aucun champ à modifier.")

    res = db.produits.update_one({"code": code}, {"$set": updates})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Produit introuvable.")

    updated = db.produits.find_one({"code": code}, {"_id": 0})
    neo4j_sync.sync_produit(updated)
    return updated


@router.delete("/{code}")
def delete_produit(code: str, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    res = db.produits.delete_one({"code": code})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Produit introuvable.")
    neo4j_sync.delete_produit(code)
    return {"message": f"Produit {code} supprimé."}