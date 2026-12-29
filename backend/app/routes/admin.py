"""Routes réservées à l'administrateur ZINORA."""

from fastapi import APIRouter, Depends, HTTPException

from app.core.databases import get_mongo_db, get_neo4j_session
from app.core.security import require_admin
from app.models.schemas import AssortimentInput, AvisModeration, CommandeStatutUpdate
from app.services import neo4j_sync

router = APIRouter(prefix="/api/admin", tags=["Administration"])


@router.get("/dashboard")
def dashboard(_admin: dict = Depends(require_admin)):
    """Statistiques temps réel calculées via des pipelines MongoDB ($facet, $unwind, $group, $lookup)."""
    db = get_mongo_db()

    facet_res = list(
        db.commandes.aggregate([
            {
                "$facet": {
                    "par_statut": [
                        {"$group": {"_id": "$statut", "nb_commandes": {"$sum": 1}, "total_dh": {"$sum": "$total"}}},
                        {"$sort": {"total_dh": -1}},
                    ],
                    "resume_global": [
                        {"$group": {"_id": None, "total_commandes": {"$sum": 1}, "ca_total": {"$sum": "$total"}, "panier_moyen": {"$avg": "$total"}}},
                        {"$project": {"_id": 0, "total_commandes": 1, "ca_total": 1, "panier_moyen": {"$round": ["$panier_moyen", 2]}}},
                    ],
                }
            }
        ])
    )[0]

    top_produits = list(
        db.commandes.aggregate([
            {"$unwind": "$lignes"},
            {"$group": {
                "_id": "$lignes.produit_code",
                "nom": {"$first": "$lignes.nom_produit"},
                "quantite_vendue": {"$sum": "$lignes.quantite"},
                "chiffre_affaires": {"$sum": {"$multiply": ["$lignes.quantite", "$lignes.prix_unitaire"]}},
            }},
            {"$sort": {"chiffre_affaires": -1}},
            {"$limit": 5},
        ])
    )

    notes_produits = list(
        db.produits.aggregate([
            {
                "$lookup": {
                    "from": "avis",
                    "let": {"pcode": "$code"},
                    "pipeline": [
                        {"$match": {"$expr": {"$and": [{"$eq": ["$produit_code", "$$pcode"]}, {"$eq": ["$statut", "Approuve"]}]}}}
                    ],
                    "as": "avis_ok",
                }
            },
            {"$project": {"_id": 0, "code": 1, "nom": 1, "nb_avis": {"$size": "$avis_ok"}, "note_moyenne": {"$round": [{"$avg": "$avis_ok.note"}, 2]}}},
            {"$match": {"nb_avis": {"$gt": 0}}},
            {"$sort": {"note_moyenne": -1, "nb_avis": -1}},
            {"$limit": 5},
        ])
    )

    return {
        "compteurs": {
            "produits": db.produits.count_documents({}),
            "categories": db.categories.count_documents({}),
            "clientes": db.utilisateurs.count_documents({"role": "cliente"}),
            "commandes": db.commandes.count_documents({}),
            "avis_en_attente": db.avis.count_documents({"statut": "En attente"}),
        },
        "commandes_stats": facet_res,
        "top_produits": top_produits,
        "notes_produits": notes_produits,
    }


@router.get("/clientes")
def list_clientes(_admin: dict = Depends(require_admin)):
    return list(
        get_mongo_db().utilisateurs.find({"role": "cliente"}, {"_id": 0, "mot_de_passe_hash": 0}).sort("code", 1)
    )


@router.get("/commandes")
def list_all_commandes(_admin: dict = Depends(require_admin)):
    return list(get_mongo_db().commandes.find({}, {"_id": 0}).sort("date_commande", -1))


@router.put("/commandes/{code}")
def update_commande_statut(code: str, payload: CommandeStatutUpdate, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    res = db.commandes.update_one({"code": code}, {"$set": {"statut": payload.statut}})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Commande introuvable.")
    return db.commandes.find_one({"code": code}, {"_id": 0})


@router.get("/avis")
def list_all_avis(_admin: dict = Depends(require_admin)):
    return list(get_mongo_db().avis.find({}, {"_id": 0}).sort("date_avis", -1))


@router.put("/avis/{code}")
def moderate_avis(code: str, payload: AvisModeration, _admin: dict = Depends(require_admin)):
    db = get_mongo_db()
    res = db.avis.update_one({"code": code}, {"$set": {"statut": payload.statut}})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Avis introuvable.")
    av = db.avis.find_one({"code": code}, {"_id": 0})
    if av["statut"] == "Approuve" and av["note"] >= 4:
        neo4j_sync.sync_avis_aime(av["client_code"], av["produit_code"], av["note"])
    return av


@router.get("/assortiments")
def list_assortiments(_admin: dict = Depends(require_admin)):
    with get_neo4j_session() as session:
        rows = session.run(
            """
            MATCH (p1:Produit)-[r:ASSORTI_A]->(p2:Produit)
            RETURN p1.code AS produit_a, p1.nom AS nom_a,
                   p2.code AS produit_b, p2.nom AS nom_b,
                   r.score AS score, r.raison AS raison
            ORDER BY r.score DESC
            """
        )
        return [dict(r) for r in rows]


@router.post("/assortiments")
def upsert_assortiment(payload: AssortimentInput, _admin: dict = Depends(require_admin)):
    if payload.produit_a == payload.produit_b:
        raise HTTPException(status_code=400, detail="Les deux produits doivent être différents.")
    db = get_mongo_db()
    if not db.produits.find_one({"code": payload.produit_a}) or not db.produits.find_one({"code": payload.produit_b}):
        raise HTTPException(status_code=404, detail="Un des produits est introuvable.")
    ok = neo4j_sync.sync_assortiment(payload.produit_a, payload.produit_b, payload.score, payload.raison)
    if not ok:
        raise HTTPException(status_code=503, detail="Erreur lors de la synchronisation Neo4j.")
    return {"message": "Assortiment enregistré dans Neo4j.", "data": payload.model_dump()}


@router.delete("/assortiments/{code_a}/{code_b}")
def remove_assortiment(code_a: str, code_b: str, _admin: dict = Depends(require_admin)):
    neo4j_sync.delete_assortiment(code_a, code_b)
    return {"message": f"Assortiment {code_a} <-> {code_b} supprimé."}


@router.post("/sync-neo4j")
def trigger_sync_neo4j(_admin: dict = Depends(require_admin)):
    """Relance une réconciliation idempotente complète MongoDB -> Neo4j."""
    try:
        stats = neo4j_sync.full_sync_from_mongo()
        return {"message": "Synchronisation MongoDB -> Neo4j terminée.", "stats": stats}
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Neo4j inaccessible. Vérifiez que TP2-Neo4j est démarré. ({type(exc).__name__})",
        )