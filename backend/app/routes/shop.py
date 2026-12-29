"""Routes cliente : favoris, panier, commandes et avis."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.databases import get_mongo_db
from app.core.security import get_current_user
from app.models.schemas import AvisCreate, PanierItemInput
from app.routes.auth import _next_code
from app.services import neo4j_sync

router = APIRouter(prefix="/api", tags=["Boutique Cliente"])


# --- FAVORIS ---
@router.get("/favoris")
def get_favoris(user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    codes = user.get("favoris", [])
    if not codes:
        return []
    return list(db.produits.find({"code": {"$in": codes}}, {"_id": 0}))


@router.post("/favoris/{produit_code}")
def add_favori(produit_code: str, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    if not db.produits.find_one({"code": produit_code}):
        raise HTTPException(status_code=404, detail="Produit introuvable.")
    db.utilisateurs.update_one(
        {"code": user["code"]},
        {"$addToSet": {"favoris": produit_code}},
    )
    neo4j_sync.sync_favori(user["code"], produit_code, add=True)
    return {"message": f"{produit_code} ajouté aux favoris."}


@router.delete("/favoris/{produit_code}")
def remove_favori(produit_code: str, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    db.utilisateurs.update_one(
        {"code": user["code"]},
        {"$pull": {"favoris": produit_code}},
    )
    neo4j_sync.sync_favori(user["code"], produit_code, add=False)
    return {"message": f"{produit_code} retiré des favoris."}


# --- PANIER ---
@router.get("/panier")
def get_panier(user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    panier = db.paniers.find_one({"client_code": user["code"]}, {"_id": 0})
    if not panier:
        return {"client_code": user["code"], "articles": [], "total": 0}
    articles_enrichis = []
    total = 0
    for art in panier.get("articles", []):
        prod = db.produits.find_one({"code": art["produit_code"]}, {"_id": 0})
        if prod:
            sous_total = prod["prix"] * art["quantite"]
            total += sous_total
            articles_enrichis.append({
                "produit_code": prod["code"],
                "nom": prod["nom"],
                "prix_unitaire": prod["prix"],
                "quantite": art["quantite"],
                "sous_total": sous_total,
                "image_url": prod.get("image_url", ""),
            })
    return {"client_code": user["code"], "articles": articles_enrichis, "total": total}


@router.post("/panier")
def add_to_panier(payload: PanierItemInput, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    prod = db.produits.find_one({"code": payload.produit_code})
    if not prod:
        raise HTTPException(status_code=404, detail="Produit introuvable.")
    if prod["stock"] < payload.quantite:
        raise HTTPException(status_code=400, detail="Stock insuffisant.")

    panier = db.paniers.find_one({"client_code": user["code"]})
    articles = panier.get("articles", []) if panier else []
    found = False
    for art in articles:
        if art["produit_code"] == payload.produit_code:
            art["quantite"] += payload.quantite
            art["prix_unitaire"] = prod["prix"]
            found = True
            break
    if not found:
        articles.append({
            "produit_code": prod["code"],
            "quantite": payload.quantite,
            "prix_unitaire": prod["prix"],
        })

    db.paniers.update_one(
        {"client_code": user["code"]},
        {"$set": {"articles": articles, "date_modification": datetime.now(timezone.utc)}},
        upsert=True,
    )
    return get_panier(user)


@router.delete("/panier/{produit_code}")
def remove_from_panier(produit_code: str, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    db.paniers.update_one(
        {"client_code": user["code"]},
        {
            "$pull": {"articles": {"produit_code": produit_code}},
            "$set": {"date_modification": datetime.now(timezone.utc)},
        },
    )
    return get_panier(user)


# --- COMMANDES ---
@router.post("/commandes", status_code=status.HTTP_201_CREATED)
def create_commande(user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    panier = db.paniers.find_one({"client_code": user["code"]})
    if not panier or not panier.get("articles"):
        raise HTTPException(status_code=400, detail="Votre panier est vide.")

    lignes = []
    total = 0
    # Vérifie le stock et recalcule les prix côté serveur (jamais côté client !)
    for art in panier["articles"]:
        prod = db.produits.find_one({"code": art["produit_code"]})
        if not prod:
            raise HTTPException(status_code=404, detail=f"Produit {art['produit_code']} introuvable.")
        if prod["stock"] < art["quantite"]:
            raise HTTPException(status_code=400, detail=f"Stock insuffisant pour {prod['nom']}.")
        lignes.append({
            "produit_code": prod["code"],
            "nom_produit": prod["nom"],
            "quantite": art["quantite"],
            "prix_unitaire": prod["prix"],
        })
        total += prod["prix"] * art["quantite"]

    # Décrémente le stock
    for ligne in lignes:
        db.produits.update_one(
            {"code": ligne["produit_code"]},
            {"$inc": {"stock": -ligne["quantite"]}},
        )

    cmd = {
        "code": _next_code(db.commandes, "CMD"),
        "client_code": user["code"],
        "date_commande": datetime.now(timezone.utc),
        "statut": "En cours",
        "lignes": lignes,
        "total": total,
    }
    db.commandes.insert_one(cmd)
    db.paniers.update_one(
        {"client_code": user["code"]},
        {"$set": {"articles": [], "date_modification": datetime.now(timezone.utc)}},
    )
    neo4j_sync.sync_commande(cmd)
    cmd.pop("_id", None)
    return cmd


@router.get("/commandes/mes-commandes")
def list_my_commandes(user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    return list(db.commandes.find({"client_code": user["code"]}, {"_id": 0}).sort("date_commande", -1))


# --- AVIS ---
@router.post("/avis", status_code=status.HTTP_201_CREATED)
def create_avis(payload: AvisCreate, user: dict = Depends(get_current_user)):
    db = get_mongo_db()
    if not db.produits.find_one({"code": payload.produit_code}):
        raise HTTPException(status_code=404, detail="Produit introuvable.")
    doc = {
        "code": _next_code(db.avis, "AVIS"),
        "produit_code": payload.produit_code,
        "client_code": user["code"],
        "note": payload.note,
        "commentaire": payload.commentaire.strip(),
        "statut": "Approuve",
        "date_avis": datetime.now(timezone.utc),
    }
    db.avis.insert_one(doc)
    if doc["note"] >= 4:
        neo4j_sync.sync_avis_aime(user["code"], doc["produit_code"], doc["note"])
    doc.pop("_id", None)
    return doc