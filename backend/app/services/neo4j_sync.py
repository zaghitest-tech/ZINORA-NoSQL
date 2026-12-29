"""
Service de synchronisation incrémentale MongoDB -> Neo4j.
Règle d'or ZINORA : on écrit d'abord dans MongoDB (source de vérité),
puis on met à jour Neo4j via les fonctions ci-dessous.
"""

from app.core.databases import get_neo4j_session


def _safe_run(fn, *args, **kwargs) -> bool:
    """Exécute une opération Neo4j et journalise proprement toute erreur sans bloquer MongoDB."""
    try:
        with get_neo4j_session() as session:
            fn(session, *args, **kwargs)
        return True
    except Exception as exc:
        print(f"[SYNC Neo4j WARN] {fn.__name__} a échoué : {exc}")
        return False


def sync_client(user: dict) -> bool:
    """Crée ou met à jour un nœud Client et ses relations PREFERE."""
    def _run(session):
        prefs = user.get("preferences", {})
        code = user["code"]
        session.run(
            """
            MERGE (c:Client {code: $code})
            SET c.prenom = $prenom, c.ville = $ville, c.budget_max = $budget_max
            WITH c
            OPTIONAL MATCH (c)-[r:PREFERE]->()
            DELETE r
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
            code=code,
            prenom=user.get("prenom", ""),
            ville=user.get("ville", ""),
            budget_max=prefs.get("budget_max", 0),
            styles=prefs.get("styles", []),
            couleurs=prefs.get("couleurs", []),
        )
    return _safe_run(_run)


def sync_produit(prod: dict) -> bool:
    """Crée ou met à jour un nœud Produit et ses attributs graphe."""
    def _run(session):
        car = prod.get("caracteristiques", {})
        session.run(
            """
            MERGE (pr:Produit {code: $code})
            SET pr.nom = $nom, pr.prix = $prix, pr.categorie = $categorie
            WITH pr
            OPTIONAL MATCH (pr)-[old:APPARTIENT_A|A_COULEUR|A_STYLE|ADAPTE_A]->()
            DELETE old
            WITH pr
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
            code=prod["code"],
            nom=prod["nom"],
            prix=prod["prix"],
            categorie=prod["categorie"],
            couleur=car.get("couleur"),
            style=car.get("style"),
            occasions=prod.get("occasions", []),
        )
    return _safe_run(_run)


def delete_produit(code: str) -> bool:
    """Supprime un nœud Produit et toutes ses relations dans Neo4j."""
    def _run(session):
        session.run("MATCH (p:Produit {code: $code}) DETACH DELETE p", code=code)
    return _safe_run(_run)


def sync_favori(client_code: str, prod_code: str, add: bool = True) -> bool:
    """Ajoute ou retire une relation AIME (favori)."""
    def _run(session):
        if add:
            session.run(
                """
                MATCH (c:Client {code: $cc}), (p:Produit {code: $pc})
                MERGE (c)-[r:AIME]->(p)
                SET r.source = 'favori'
                """,
                cc=client_code, pc=prod_code,
            )
        else:
            session.run(
                "MATCH (c:Client {code: $cc})-[r:AIME {source: 'favori'}]->(p:Produit {code: $pc}) DELETE r",
                cc=client_code, pc=prod_code,
            )
    return _safe_run(_run)


def sync_commande(cmd: dict) -> bool:
    """Crée les relations A_ACHETE pour chaque ligne de commande."""
    def _run(session):
        date_str = cmd["date_commande"].isoformat()
        for ligne in cmd.get("lignes", []):
            session.run(
                """
                MATCH (c:Client {code: $cc}), (p:Produit {code: $pc})
                MERGE (c)-[r:A_ACHETE {commande_code: $cmd_code}]->(p)
                SET r.date = $date, r.quantite = $qty
                """,
                cc=cmd["client_code"],
                pc=ligne["produit_code"],
                cmd_code=cmd["code"],
                date=date_str,
                qty=ligne["quantite"],
            )
    return _safe_run(_run)


def sync_avis_aime(client_code: str, prod_code: str, note: int) -> bool:
    """Ajoute une relation AIME si un avis approuvé a une note >= 4."""
    if note < 4:
        return True
    def _run(session):
        session.run(
            """
            MATCH (c:Client {code: $cc}), (p:Produit {code: $pc})
            MERGE (c)-[r:AIME]->(p)
            SET r.source = 'avis', r.note = $note
            """,
            cc=client_code, pc=prod_code, note=note,
        )
    return _safe_run(_run)


def sync_assortiment(code_a: str, code_b: str, score: float, raison: str) -> bool:
    """Crée ou met à jour une relation ASSORTI_A entre deux produits."""
    def _run(session):
        session.run(
            """
            MATCH (p1:Produit {code: $a}), (p2:Produit {code: $b})
            MERGE (p1)-[r:ASSORTI_A]->(p2)
            SET r.score = $score, r.raison = $raison
            """,
            a=code_a, b=code_b, score=score, raison=raison,
        )
    return _safe_run(_run)


def delete_assortiment(code_a: str, code_b: str) -> bool:
    """Supprime une relation ASSORTI_A entre deux produits."""
    def _run(session):
        session.run(
            "MATCH (p1:Produit {code: $a})-[r:ASSORTI_A]-(p2:Produit {code: $b}) DELETE r",
            a=code_a, b=code_b,
        )
    return _safe_run(_run)


def full_sync_from_mongo() -> dict:
    """
    Réconciliation idempotente complète MongoDB -> Neo4j (grâce à MERGE).
    Peut être appelée au démarrage de FastAPI ou via le bouton Admin.
    """
    from app.core.databases import get_mongo_db, get_neo4j_driver

    get_neo4j_driver().verify_connectivity()
    db = get_mongo_db()
    stats = {"produits": 0, "clientes": 0, "commandes": 0, "avis_aimes": 0, "erreurs": 0}

    for p in db.produits.find():
        if sync_produit(p):
            stats["produits"] += 1
        else:
            stats["erreurs"] += 1

    for u in db.utilisateurs.find({"role": "cliente"}):
        if sync_client(u):
            stats["clientes"] += 1
        else:
            stats["erreurs"] += 1
        for pc in u.get("favoris", []):
            sync_favori(u["code"], pc, add=True)

    for cmd in db.commandes.find():
        if sync_commande(cmd):
            stats["commandes"] += 1
        else:
            stats["erreurs"] += 1

    for av in db.avis.find({"statut": "Approuve", "note": {"$gte": 4}}):
        if sync_avis_aime(av["client_code"], av["produit_code"], av["note"]):
            stats["avis_aimes"] += 1
        else:
            stats["erreurs"] += 1

    return stats