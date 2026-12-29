"""
Synchronisation MongoDB -> Neo4j pour ZINORA.
- Source de vérité : MongoDB (zinora_db)
- Base Neo4j dédiée : zinora
- Construit les nœuds : Client, Produit, Categorie, Couleur, Style, Occasion
- Construit les relations : A_ACHETE, AIME, PREFERE, APPARTIENT_A, A_COULEUR, A_STYLE, ADAPTE_A, ASSORTI_A
- Idempotent (MERGE) : peut être relancé sans créer de doublons.
"""

import getpass
import os
from pymongo import MongoClient
from neo4j import GraphDatabase

# Connexion MongoDB
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGODB_DB_NAME", "zinora_db")

# Connexion Neo4j (mot de passe demandé de façon sécurisée si absent de l'env)
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "zinora")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD") or getpass.getpass("Mot de passe Neo4j : ")

# Paires d'assortiment curatées pour 'Complete My Look' : (code_a, code_b, score, raison)
ASSORTIMENTS = [
    ("PROD-001", "PROD-004", 0.95, "Même style traditionnel doré"),
    ("PROD-001", "PROD-007", 0.92, "Même finition dorée traditionnelle"),
    ("PROD-001", "PROD-010", 0.94, "Duo bracelet et boucles dorés assortis"),
    ("PROD-001", "PROD-016", 0.88, "Complète un look de mariage doré"),
    ("PROD-004", "PROD-010", 0.93, "Parure collier et boucles dorés"),
    ("PROD-004", "PROD-013", 0.90, "Assorti pour caftan traditionnel doré"),
    ("PROD-007", "PROD-010", 0.89, "Rappel doré délicat"),
    ("PROD-010", "PROD-016", 0.85, "Harmonie dorée de soirée"),
    ("PROD-003", "PROD-013", 0.92, "Manchette et mdamma ciselées"),
    ("PROD-005", "PROD-008", 0.96, "Même pierre vert émeraude"),
    ("PROD-005", "PROD-012", 0.95, "Parure émeraude pour caftan"),
    ("PROD-005", "PROD-014", 0.91, "Ensemble complet vert émeraude"),
    ("PROD-008", "PROD-012", 0.93, "Bague et boucles vert émeraude"),
    ("PROD-012", "PROD-016", 0.87, "Contraste émeraude et pochette dorée"),
    ("PROD-001", "PROD-005", 0.86, "Doré qui sublime le vert émeraude"),
    ("PROD-001", "PROD-012", 0.84, "Doré assorti au vert émeraude"),
    ("PROD-006", "PROD-011", 0.95, "Harmonie moderne rose poudré"),
    ("PROD-006", "PROD-017", 0.90, "Rappel rose poudré velours"),
    ("PROD-011", "PROD-017", 0.88, "Accessoires rose poudré assortis"),
    ("PROD-002", "PROD-006", 0.83, "Perles blanches et rose nacré"),
    ("PROD-002", "PROD-009", 0.94, "Duo argent 925 moderne"),
    ("PROD-009", "PROD-018", 0.86, "Look épuré soir argent et noir"),
    ("PROD-002", "PROD-015", 0.89, "Finition argentée assortie"),
    ("PROD-015", "PROD-018", 0.84, "Contraste argent et noir chic"),
]


def setup_constraints(session):
    """Contraintes d'unicité pour éviter tout doublon dans le graphe."""
    queries = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Client) REQUIRE c.code IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Produit) REQUIRE p.code IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (cat:Categorie) REQUIRE cat.nom IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (coul:Couleur) REQUIRE coul.nom IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (s:Style) REQUIRE s.nom IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (o:Occasion) REQUIRE o.nom IS UNIQUE",
    ]
    for q in queries:
        session.run(q)


def sync_all():
    mongo_db = MongoClient(MONGODB_URI)[DB_NAME]
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    driver.verify_connectivity()

    with driver.session(database=NEO4J_DATABASE) as session:
        setup_constraints(session)

        for p in mongo_db.produits.find():
            car = p.get("caracteristiques", {})
            session.run(
                """
                MERGE (pr:Produit {code: $code})
                SET pr.nom = $nom, pr.prix = $prix, pr.categorie = $categorie
                MERGE (cat:Categorie {nom: $categorie})
                MERGE (pr)-[:APPARTIENT_A]->(cat)
                WITH pr
                FOREACH (coul IN CASE WHEN $couleur IS NOT NULL THEN [$couleur] ELSE [] END |
                    MERGE (c:Couleur {nom: coul})
                    MERGE (pr)-[:A_COULEUR]->(c)
                )
                FOREACH (sty IN CASE WHEN $style IS NOT NULL THEN [$style] ELSE [] END |
                    MERGE (s:Style {nom: sty})
                    MERGE (pr)-[:A_STYLE]->(s)
                )
                FOREACH (occ IN $occasions |
                    MERGE (o:Occasion {nom: occ})
                    MERGE (pr)-[:ADAPTE_A]->(o)
                )
                """,
                code=p["code"],
                nom=p["nom"],
                prix=p["prix"],
                categorie=p["categorie"],
                couleur=car.get("couleur"),
                style=car.get("style"),
                occasions=p.get("occasions", []),
            )

        for u in mongo_db.utilisateurs.find({"role": "cliente"}):
            prefs = u.get("preferences", {})
            session.run(
                """
                MERGE (c:Client {code: $code})
                SET c.prenom = $prenom, c.ville = $ville, c.budget_max = $budget_max
                WITH c
                FOREACH (sty IN $styles |
                    MERGE (s:Style {nom: sty})
                    MERGE (c)-[:PREFERE]->(s)
                )
                FOREACH (coul IN $couleurs |
                    MERGE (co:Couleur {nom: coul})
                    MERGE (c)-[:PREFERE]->(co)
                )
                """,
                code=u["code"],
                prenom=u["prenom"],
                ville=u.get("ville", ""),
                budget_max=prefs.get("budget_max", 0),
                styles=prefs.get("styles", []),
                couleurs=prefs.get("couleurs", []),
            )
            for prod_code in u.get("favoris", []):
                session.run(
                    """
                    MATCH (c:Client {code: $client_code}), (p:Produit {code: $prod_code})
                    MERGE (c)-[r:AIME]->(p)
                    SET r.source = 'favori'
                    """,
                    client_code=u["code"],
                    prod_code=prod_code,
                )

        for cmd in mongo_db.commandes.find():
            date_str = cmd["date_commande"].isoformat()
            for ligne in cmd.get("lignes", []):
                session.run(
                    """
                    MATCH (c:Client {code: $client_code}), (p:Produit {code: $prod_code})
                    MERGE (c)-[r:A_ACHETE {commande_code: $cmd_code}]->(p)
                    SET r.date = $date, r.quantite = $quantite
                    """,
                    client_code=cmd["client_code"],
                    prod_code=ligne["produit_code"],
                    cmd_code=cmd["code"],
                    date=date_str,
                    quantite=ligne["quantite"],
                )

        for av in mongo_db.avis.find({"statut": "Approuve", "note": {"$gte": 4}}):
            session.run(
                """
                MATCH (c:Client {code: $client_code}), (p:Produit {code: $prod_code})
                MERGE (c)-[r:AIME]->(p)
                SET r.source = 'avis', r.note = $note
                """,
                client_code=av["client_code"],
                prod_code=av["produit_code"],
                note=av["note"],
            )

        for a, b, score, raison in ASSORTIMENTS:
            session.run(
                """
                MATCH (p1:Produit {code: $a}), (p2:Produit {code: $b})
                MERGE (p1)-[r:ASSORTI_A]->(p2)
                SET r.score = $score, r.raison = $raison
                """,
                a=a, b=b, score=score, raison=raison,
            )

        print(f"=== Synchronisation MongoDB -> Neo4j (base '{NEO4J_DATABASE}') terminée ===")
        print("\nNœuds :")
        for row in session.run("MATCH (n) RETURN labels(n)[0] AS label, count(*) AS total ORDER BY label"):
            print(f"  - {row['label']}: {row['total']}")
        print("\nRelations :")
        for row in session.run("MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS total ORDER BY type"):
            print(f"  - {row['type']}: {row['total']}")

    driver.close()


if __name__ == "__main__":
    sync_all()