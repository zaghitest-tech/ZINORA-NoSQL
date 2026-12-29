"""
Démonstration des exigences académiques MongoDB pour ZINORA :
- Agrégations : $unwind, $group, $lookup, $facet
- Index uniques et index composés
- Analyse de performance réelle avec explain("executionStats")
"""

import os
from pymongo import MongoClient, ASCENDING, DESCENDING

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGODB_DB_NAME", "zinora_db")

db = MongoClient(MONGODB_URI)[DB_NAME]


def get_stages(plan):
    """Extrait les étapes du plan d'exécution (ex: COLLSCAN ou FETCH -> IXSCAN)."""
    stages = []
    if isinstance(plan, dict):
        if "stage" in plan:
            stages.append(plan["stage"])
        for key in ("inputStage", "queryPlan"):
            if key in plan:
                stages.extend(get_stages(plan[key]))
    return " -> ".join(stages)


def show_explain(label: str, filt: dict):
    """Exécute explain('executionStats') sur db.produits et affiche les vraies métriques."""
    exp = db.command(
        "explain",
        {"find": "produits", "filter": filt},
        verbosity="executionStats",
    )
    stats = exp["executionStats"]
    stages = get_stages(exp["queryPlanner"]["winningPlan"])
    print(f"\n[{label}]")
    print(f"  Plan d'exécution   : {stages}")
    print(f"  Documents examinés : {stats['totalDocsExamined']}")
    print(f"  Clés index examinées: {stats['totalKeysExamined']}")
    print(f"  Résultats retournés: {stats['nReturned']}")
    print(f"  Temps (ms)         : {stats['executionTimeMillis']}")


# ---------------------------------------------------------
# 1. AGRÉGATION 1 : $unwind + $group (Top produits vendus)
# ---------------------------------------------------------
print("=== 1. Top 5 produits les plus vendus ($unwind + $group) ===")
pipeline_top_produits = [
    {"$unwind": "$lignes"},
    {
        "$group": {
            "_id": "$lignes.produit_code",
            "nom": {"$first": "$lignes.nom_produit"},
            "quantite_vendue": {"$sum": "$lignes.quantite"},
            "chiffre_affaires": {
                "$sum": {"$multiply": ["$lignes.quantite", "$lignes.prix_unitaire"]}
            },
        }
    },
    {"$sort": {"chiffre_affaires": -1}},
    {"$limit": 5},
]
for doc in db.commandes.aggregate(pipeline_top_produits):
    print(" ", doc)

# ---------------------------------------------------------
# 2. AGRÉGATION 2 : $lookup (Produits + moyenne des avis)
# ---------------------------------------------------------
print("\n=== 2. Produits avec note moyenne des avis approuvés ($lookup) ===")
pipeline_avis = [
    {
        "$lookup": {
            "from": "avis",
            "let": {"pcode": "$code"},
            "pipeline": [
                {
                    "$match": {
                        "$expr": {
                            "$and": [
                                {"$eq": ["$produit_code", "$$pcode"]},
                                {"$eq": ["$statut", "Approuve"]},
                            ]
                        }
                    }
                }
            ],
            "as": "avis_approuves",
        }
    },
    {
        "$project": {
            "_id": 0,
            "code": 1,
            "nom": 1,
            "nb_avis": {"$size": "$avis_approuves"},
            "note_moyenne": {"$round": [{"$avg": "$avis_approuves.note"}, 2]},
        }
    },
    {"$match": {"nb_avis": {"$gt": 0}}},
    {"$sort": {"note_moyenne": -1, "nb_avis": -1}},
    {"$limit": 5},
]
for doc in db.produits.aggregate(pipeline_avis):
    print(" ", doc)

# ---------------------------------------------------------
# 3. AGRÉGATION 3 : $facet (Tableau de bord multi-analyses)
# ---------------------------------------------------------
print("\n=== 3. Tableau de bord multi-analyses ($facet) ===")
pipeline_facet = [
    {
        "$facet": {
            "par_statut": [
                {"$group": {"_id": "$statut", "nb_commandes": {"$sum": 1}, "total_dh": {"$sum": "$total"}}},
                {"$sort": {"total_dh": -1}},
            ],
            "resume_global": [
                {
                    "$group": {
                        "_id": None,
                        "total_commandes": {"$sum": 1},
                        "ca_total": {"$sum": "$total"},
                        "panier_moyen": {"$avg": "$total"},
                    }
                },
                {
                    "$project": {
                        "_id": 0,
                        "total_commandes": 1,
                        "ca_total": 1,
                        "panier_moyen": {"$round": ["$panier_moyen", 2]},
                    }
                },
            ],
            "grosses_commandes": [
                {"$sort": {"total": -1}},
                {"$limit": 3},
                {"$project": {"_id": 0, "code": 1, "client_code": 1, "total": 1}},
            ],
        }
    }
]
facet_res = list(db.commandes.aggregate(pipeline_facet))[0]
for section, data in facet_res.items():
    print(f"  {section}: {data}")

# ---------------------------------------------------------
# 4. EXPLAIN AVANT INDEX + CRÉATION DES INDEX + EXPLAIN APRÈS
# ---------------------------------------------------------
print("\n=== 4. Analyse explain('executionStats') et Index composés ===")
test_filter = {
    "categorie": "Bracelet",
    "caracteristiques.couleur": "Dore",
    "prix": {"$lte": 200},
}

already_indexed = "idx_prod_cat_coul_prix" in db.produits.index_information()
if not already_indexed:
    show_explain("AVANT index composé (COLLSCAN attendu)", test_filter)
else:
    print("  (Note : idx_prod_cat_coul_prix existe déjà, mesure AVANT ignorée.)")

# Index uniques (intégrité des identifiants métier)
db.utilisateurs.create_index([("email", ASCENDING)], unique=True, name="uniq_user_email")
db.utilisateurs.create_index([("code", ASCENDING)], unique=True, name="uniq_user_code")
db.categories.create_index([("code", ASCENDING)], unique=True, name="uniq_cat_code")
db.produits.create_index([("code", ASCENDING)], unique=True, name="uniq_prod_code")
db.commandes.create_index([("code", ASCENDING)], unique=True, name="uniq_cmd_code")
db.avis.create_index([("code", ASCENDING)], unique=True, name="uniq_avis_code")
db.paniers.create_index([("client_code", ASCENDING)], unique=True, name="uniq_panier_client")

# Index composés (performance des filtres fréquents)
db.produits.create_index(
    [("categorie", ASCENDING), ("caracteristiques.couleur", ASCENDING), ("prix", ASCENDING)],
    name="idx_prod_cat_coul_prix",
)
db.commandes.create_index(
    [("client_code", ASCENDING), ("date_commande", DESCENDING)],
    name="idx_cmd_client_date",
)
db.avis.create_index(
    [("produit_code", ASCENDING), ("statut", ASCENDING)],
    name="idx_avis_prod_statut",
)

print("\nIndex créés avec succès !")
show_explain("APRÈS index composé (IXSCAN attendu)", test_filter)