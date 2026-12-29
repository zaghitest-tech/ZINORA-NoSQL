"""
Démonstration des requêtes Cypher académiques sur la base Neo4j 'zinora'.
Couvre : MATCH, OPTIONAL MATCH, WITH, WHERE, UNWIND, COLLECT, agrégations,
parcours multi-sauts, similarité de Jaccard, recommandations et centralité.
"""

import getpass
import os
from neo4j import GraphDatabase

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "zinora")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD") or getpass.getpass("Mot de passe Neo4j : ")

QUERIES = [
    (
        "1. Profil complet de Salma (MATCH + OPTIONAL MATCH + COLLECT)",
        """
        MATCH (c:Client {code: 'CLI-001'})
        OPTIONAL MATCH (c)-[:A_ACHETE]->(pa:Produit)
        OPTIONAL MATCH (c)-[:AIME]->(pf:Produit)
        OPTIONAL MATCH (c)-[:PREFERE]->(pref)
        RETURN c.prenom AS cliente,
               collect(DISTINCT pa.nom) AS achetes,
               collect(DISTINCT pf.nom) AS aimes,
               collect(DISTINCT pref.nom) AS preferences
        """,
    ),
    (
        "2. Clientes similaires à Salma — Similarité de Jaccard (WITH + WHERE)",
        """
        MATCH (c1:Client {code: 'CLI-001'})-[:A_ACHETE]->(p:Produit)
        WITH c1, collect(DISTINCT p.code) AS set1
        MATCH (c2:Client)-[:A_ACHETE]->(p2:Produit)
        WHERE c2.code <> c1.code
        WITH c1, set1, c2, collect(DISTINCT p2.code) AS set2
        WITH c2, set1, set2, [x IN set1 WHERE x IN set2] AS communs
        WHERE size(communs) > 0
        WITH c2, size(communs) AS inter,
             size(set1) + size(set2) - size(communs) AS union_size
        RETURN c2.code AS code, c2.prenom AS cliente,
               inter AS produits_communs,
               round(toFloat(inter) / union_size, 3) AS jaccard
        ORDER BY jaccard DESC
        LIMIT 5
        """,
    ),
    (
        "3. Recommandation collaborative multi-sauts pour Salma (avec explication)",
        """
        MATCH (c1:Client {code: 'CLI-001'})-[:A_ACHETE]->(commun:Produit)<-[:A_ACHETE]-(c2:Client)-[:A_ACHETE]->(reco:Produit)
        WHERE c2.code <> c1.code AND NOT (c1)-[:A_ACHETE]->(reco)
        WITH reco, collect(DISTINCT c2.prenom) AS clientes_similaires, count(DISTINCT c2) AS score
        RETURN reco.code AS code, reco.nom AS produit, reco.prix AS prix,
               score, clientes_similaires
        ORDER BY score DESC, reco.prix ASC
        LIMIT 5
        """,
    ),
    (
        "4. Recommandation par contenu pour Aya CLI-010 (Cold Start : 0 achat !)",
        """
        MATCH (c:Client {code: 'CLI-010'})-[:PREFERE]->(pref)<-[:A_COULEUR|A_STYLE]-(p:Produit)
        WHERE NOT (c)-[:A_ACHETE]->(p) AND p.prix <= c.budget_max
        WITH p, collect(DISTINCT pref.nom) AS criteres_communs, count(DISTINCT pref) AS score
        RETURN p.code AS code, p.nom AS produit, p.prix AS prix, score, criteres_communs
        ORDER BY score DESC, p.prix ASC
        LIMIT 5
        """,
    ),
    (
        "5. Centralité / Produits les plus connectés (agrégations)",
        """
        MATCH (p:Produit)
        OPTIONAL MATCH (c:Client)-[:A_ACHETE]->(p)
        WITH p, count(DISTINCT c) AS nb_clients
        OPTIONAL MATCH (p)-[:ASSORTI_A]-(voisin:Produit)
        WITH p, nb_clients, count(DISTINCT voisin) AS nb_assortiments
        RETURN p.code AS code, p.nom AS produit, nb_clients, nb_assortiments
        ORDER BY nb_clients DESC, nb_assortiments DESC
        LIMIT 5
        """,
    ),
    (
        "6. Complete My Look — Assortiments (UNWIND + ASSORTI_A)",
        """
        UNWIND ['PROD-001', 'PROD-005'] AS seed_code
        MATCH (p:Produit {code: seed_code})-[r:ASSORTI_A]-(assorti:Produit)
        WHERE NOT assorti.code IN ['PROD-001', 'PROD-005']
        RETURN p.nom AS produit_depart, assorti.nom AS recommande,
               assorti.prix AS prix, r.score AS score, r.raison AS raison
        ORDER BY r.score DESC
        LIMIT 6
        """,
    ),
]


def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    driver.verify_connectivity()
    with driver.session(database=NEO4J_DATABASE) as session:
        for title, cypher in QUERIES:
            print(f"\n=== {title} ===")
            rows = list(session.run(cypher))
            if not rows:
                print("  (Aucun résultat)")
            for row in rows:
                print(" ", dict(row))
    driver.close()


if __name__ == "__main__":
    main()
