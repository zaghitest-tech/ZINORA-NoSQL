"""
Moteur de recommandation ZINORA :
1. Filtrage collaboratif (Jaccard multi-sauts dans Neo4j)
2. Filtrage basé sur le contenu (similarité cosinus sur attributs et préférences)
3. Complete My Look (assortiments Neo4j ASSORTI_A sous contrainte de budget)
4. Évaluation réelle Leave-One-Out (Precision@K, Recall@K, couverture, temps)
"""

import math
import time
from collections import defaultdict
from typing import Dict, List, Set, Tuple

from app.core.databases import get_mongo_db, get_neo4j_session


# --- Helpers mathématiques (Python pur, facile à expliquer en soutenance) ---
def _product_features(prod: dict) -> Set[str]:
    """Transforme un produit MongoDB en ensemble d'attributs normalisés."""
    car = prod.get("caracteristiques", {})
    feats = {f"categorie:{prod.get('categorie', '')}"}
    for key in ("couleur", "style", "matiere"):
        val = car.get(key)
        if val:
            feats.add(f"{key}:{val}")
    for occ in prod.get("occasions", []):
        feats.add(f"occasion:{occ}")
    return feats


def _cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
    """Calcule la similarité cosinus entre deux vecteurs clairsemés (dicts)."""
    if not vec_a or not vec_b:
        return 0.0
    common = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[k] * vec_b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _jaccard_similarity(set_a: Set[str], set_b: Set[str]) -> float:
    """Calcule la similarité de Jaccard : |A ∩ B| / |A ∪ B|."""
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


def _build_user_profile_vec(user: dict, bought_codes: Set[str], prod_map: Dict[str, dict]) -> Dict[str, float]:
    """Construit le vecteur de goûts d'une cliente (préférences + produits achetés/favoris)."""
    vec: Dict[str, float] = defaultdict(float)
    prefs = user.get("preferences", {})
    for s in prefs.get("styles", []):
        vec[f"style:{s}"] += 2.0
    for c in prefs.get("couleurs", []):
        vec[f"couleur:{c}"] += 2.0
    for m in prefs.get("matieres", []):
        vec[f"matiere:{m}"] += 1.5
    for code in bought_codes | set(user.get("favoris", [])):
        if code in prod_map:
            for feat in _product_features(prod_map[code]):
                vec[feat] += 1.0
    return dict(vec)


# --- 1. FILTRAGE COLLABORATIF (via Neo4j) ---
def collaborative_recommendations(client_code: str, top_k: int = 5) -> dict:
    """Recommande des produits achetés par des clientes similaires (Jaccard dans Neo4j)."""
    t0 = time.perf_counter()
    db = get_mongo_db()
    prod_map = {p["code"]: p for p in db.produits.find({}, {"_id": 0})}

    scores: Dict[str, float] = defaultdict(float)
    reasons: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
    similaires_info = []

    try:
        with get_neo4j_session() as session:
            # Clientes similaires par Jaccard sur les produits achetés
            sim_rows = list(session.run(
                """
                MATCH (c1:Client {code: $code})-[:A_ACHETE]->(p1:Produit)
                WITH c1, collect(DISTINCT p1.code) AS set1
                MATCH (c2:Client)-[:A_ACHETE]->(p2:Produit)
                WHERE c2.code <> c1.code
                WITH set1, c2, collect(DISTINCT p2.code) AS set2
                WITH c2, set1, set2, [x IN set1 WHERE x IN set2] AS communs
                WHERE size(communs) > 0
                WITH c2, set1, set2, communs,
                     toFloat(size(communs)) / (size(set1) + size(set2) - size(communs)) AS jaccard
                RETURN c2.code AS code, c2.prenom AS prenom,
                       round(jaccard, 3) AS jaccard,
                       [x IN set2 WHERE NOT x IN set1] AS candidats
                ORDER BY jaccard DESC
                """,
                code=client_code,
            ))
    except Exception as exc:
        return {
            "methode": "collaboratif",
            "client_code": client_code,
            "execution_time_ms": round((time.perf_counter() - t0) * 1000, 2),
            "clientes_similaires": [],
            "note": f"Neo4j est arrêté ou inaccessible. Démarrez TP2-Neo4j dans Neo4j Desktop. ({type(exc).__name__})",
            "recommendations": [],
        }

    for row in sim_rows:
        similaires_info.append({
            "code": row["code"],
            "prenom": row["prenom"],
            "jaccard": row["jaccard"],
        })
        for cand in row["candidats"]:
            scores[cand] += row["jaccard"]
            reasons[cand].append((row["prenom"], row["jaccard"]))

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
    items = []
    for pcode, sc in ranked:
        if pcode not in prod_map:
            continue
        p = dict(prod_map[pcode])
        noms = ", ".join(f"{name} (Jaccard {j})" for name, j in reasons[pcode][:3])
        items.append({
            "produit": p,
            "score": round(sc, 3),
            "methode": "collaboratif",
            "explication": f"Recommandé car acheté par des clientes similaires à vous : {noms}.",
        })

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    note = None
    if not items:
        note = "Cold start : aucun achat commun trouvé dans Neo4j. Utilisez le filtrage basé sur le contenu."
    return {
        "methode": "collaboratif",
        "client_code": client_code,
        "execution_time_ms": elapsed_ms,
        "clientes_similaires": similaires_info,
        "note": note,
        "recommendations": items,
    }


# --- 2. FILTRAGE BASÉ SUR LE CONTENU (Similarité cosinus) ---
def content_based_recommendations(client_code: str, top_k: int = 5) -> dict:
    """Recommande des produits proches des préférences et achats de la cliente (cosinus)."""
    t0 = time.perf_counter()
    db = get_mongo_db()
    user = db.utilisateurs.find_one({"code": client_code}, {"_id": 0, "mot_de_passe_hash": 0})
    if not user:
        return {"methode": "contenu", "client_code": client_code, "execution_time_ms": 0.0, "recommendations": [], "note": "Cliente introuvable."}

    prod_map = {p["code"]: p for p in db.produits.find({}, {"_id": 0})}
    bought: Set[str] = set()
    for cmd in db.commandes.find({"client_code": client_code}, {"lignes.produit_code": 1}):
        for l in cmd.get("lignes", []):
            bought.add(l["produit_code"])

    user_vec = _build_user_profile_vec(user, bought, prod_map)
    budget_max = user.get("preferences", {}).get("budget_max", 0) or 0

    candidates = []
    for pcode, prod in prod_map.items():
        if pcode in bought:
            continue
        p_feats = _product_features(prod)
        p_vec = {f: 1.0 for f in p_feats}
        sim = _cosine_similarity(user_vec, p_vec)
        if sim <= 0:
            continue
        matched = [f.split(":", 1)[1] for f in sorted(p_feats) if f in user_vec]
        within_budget = (budget_max == 0) or (prod["prix"] <= budget_max)
        # Léger bonus si dans le budget de la cliente
        final_score = sim * (1.05 if within_budget else 0.90)
        budget_txt = f" et respecte votre budget ({budget_max} DH)" if (budget_max and within_budget) else ""
        candidates.append((final_score, {
            "produit": prod,
            "score": round(final_score, 3),
            "methode": "contenu",
            "dans_budget": within_budget,
            "explication": f"Correspond à vos goûts ({', '.join(matched[:4])}){budget_txt}.",
        }))

    candidates.sort(key=lambda x: x[0], reverse=True)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    return {
        "methode": "contenu",
        "client_code": client_code,
        "execution_time_ms": elapsed_ms,
        "recommendations": [item for _, item in candidates[:top_k]],
        "note": None if candidates else "Renseignez vos préférences pour obtenir des recommandations.",
    }


# --- 3. COMPLETE MY LOOK (Neo4j ASSORTI_A + budget) ---
def complete_my_look(occasion: str, couleur: str, style: str, budget_max: float) -> dict:
    """Compose un ensemble de pièces de catégories différentes assorties et <= budget_max."""
    t0 = time.perf_counter()
    db = get_mongo_db()
    prod_map = {p["code"]: p for p in db.produits.find({}, {"_id": 0})}

    with get_neo4j_session() as session:
        # Sélectionne des candidats scorés selon occasion, couleur et style
        rows = list(session.run(
            """
            MATCH (p:Produit)
            OPTIONAL MATCH (p)-[:ADAPTE_A]->(o:Occasion {nom: $occ})
            OPTIONAL MATCH (p)-[:A_COULEUR]->(co:Couleur {nom: $coul})
            OPTIONAL MATCH (p)-[:A_STYLE]->(s:Style {nom: $sty})
            WITH p,
                 (CASE WHEN o IS NOT NULL THEN 3 ELSE 0 END) +
                 (CASE WHEN co IS NOT NULL THEN 2 ELSE 0 END) +
                 (CASE WHEN s IS NOT NULL THEN 2 ELSE 0 END) AS match_score
            WHERE match_score > 0 AND p.prix <= $budget
            RETURN p.code AS code, match_score
            ORDER BY match_score DESC, p.prix ASC
            """,
            occ=occasion, coul=couleur, sty=style, budget=budget_max,
        ))
        if not rows:
            return {
                "criteres": {"occasion": occasion, "couleur": couleur, "style": style, "budget_max": budget_max},
                "look": [], "total": 0, "budget_restant": budget_max,
                "execution_time_ms": round((time.perf_counter() - t0) * 1000, 2),
                "note": "Aucun produit ne correspond à ce budget.",
            }

        anchor_code = rows[0]["code"]
        assort_rows = list(session.run(
            """
            MATCH (p:Produit {code: $anchor})-[r:ASSORTI_A]-(voisin:Produit)
            RETURN voisin.code AS code, r.score AS score, r.raison AS raison
            ORDER BY r.score DESC
            """,
            anchor=anchor_code,
        ))

    selected = []
    used_categories: Set[str] = set()
    total = 0.0

    # 1) Pièce principale
    anchor = prod_map[anchor_code]
    selected.append({
        "produit": anchor,
        "role": "Pièce principale",
        "explication": f"Choisie pour {occasion}, style {style} et couleur {anchor['caracteristiques'].get('couleur', '')}.",
    })
    used_categories.add(anchor["categorie"])
    total += anchor["prix"]

    # 2) Pièces assorties directement liées dans Neo4j (ASSORTI_A)
    for row in assort_rows:
        p = prod_map.get(row["code"])
        if not p or p["categorie"] in used_categories:
            continue
        if total + p["prix"] <= budget_max:
            selected.append({
                "produit": p,
                "role": "Assorti (Neo4j)",
                "score_assortiment": row["score"],
                "explication": f"{row['raison']} (score assortiment : {row['score']}).",
            })
            used_categories.add(p["categorie"])
            total += p["prix"]

    # 3) Complément si encore du budget et d'autres catégories correspondantes
    for row in rows[1:]:
        p = prod_map.get(row["code"])
        if not p or p["categorie"] in used_categories:
            continue
        if total + p["prix"] <= budget_max:
            selected.append({
                "produit": p,
                "role": "Complément harmonieux",
                "explication": f"Adapté à {occasion} ({p['caracteristiques'].get('couleur', '')} / {p['caracteristiques'].get('style', '')}) tout en respectant le budget.",
            })
            used_categories.add(p["categorie"])
            total += p["prix"]

    return {
        "criteres": {"occasion": occasion, "couleur": couleur, "style": style, "budget_max": budget_max},
        "look": selected,
        "total": round(total, 2),
        "budget_restant": round(budget_max - total, 2),
        "execution_time_ms": round((time.perf_counter() - t0) * 1000, 2),
        "note": None,
    }


# --- 4. ÉVALUATION & COMPARAISON RÉELLE (Leave-One-Out, sans fuite de données) ---
def evaluate_and_compare(k: int = 3) -> dict:
    """
    Compare filtrage collaboratif (Jaccard) et basé sur le contenu (Cosinus)
    par validation Leave-One-Out sur les clientes ayant >= 2 produits distincts achetés.
    Toutes les métriques sont calculées réellement sur les données MongoDB.
    """
    db = get_mongo_db()
    prod_map = {p["code"]: p for p in db.produits.find({}, {"_id": 0})}
    users = {u["code"]: u for u in db.utilisateurs.find({"role": "cliente"}, {"_id": 0, "mot_de_passe_hash": 0})}

    # Historique chronologique des produits distincts achetés par cliente
    history: Dict[str, List[str]] = defaultdict(list)
    for cmd in db.commandes.find({}).sort("date_commande", 1):
        cc = cmd["client_code"]
        for l in cmd.get("lignes", []):
            pc = l["produit_code"]
            if pc not in history[cc]:
                history[cc].append(pc)

    eval_clients = [cc for cc, prods in history.items() if len(prods) >= 2 and cc in users]
    n_eval = len(eval_clients)
    total_catalog = len(prod_map)

    if n_eval == 0:
        return {"erreur": "Pas assez de données pour l'évaluation Leave-One-Out."}

    stats = {
        "collaboratif": {"hits": 0, "recommended_unique": set(), "total_ms": 0.0, "details": []},
        "contenu": {"hits": 0, "recommended_unique": set(), "total_ms": 0.0, "details": []},
    }

    for target_cc in eval_clients:
        full_list = history[target_cc]
        held_out = full_list[-1]
        train_target = set(full_list[:-1])

        # --- Évaluation Collaborative (sans fuite de données : held_out exclu) ---
        t0 = time.perf_counter()
        collab_scores: Dict[str, float] = defaultdict(float)
        for other_cc, other_list in history.items():
            if other_cc == target_cc:
                continue
            other_set = set(other_list)
            sim = _jaccard_similarity(train_target, other_set)
            if sim > 0:
                for pcode in other_set - train_target:
                    collab_scores[pcode] += sim
        collab_top = [p for p, _ in sorted(collab_scores.items(), key=lambda x: x[1], reverse=True)[:k]]
        stats["collaboratif"]["total_ms"] += (time.perf_counter() - t0) * 1000
        c_hit = held_out in collab_top
        stats["collaboratif"]["hits"] += int(c_hit)
        stats["collaboratif"]["recommended_unique"].update(collab_top)
        stats["collaboratif"]["details"].append({
            "client_code": target_cc, "prenom": users[target_cc]["prenom"],
            "produit_cache": held_out, "top_k": collab_top, "trouve": c_hit,
        })

        # --- Évaluation Contenu (sans fuite de données : held_out exclu du profil) ---
        t1 = time.perf_counter()
        u_clean = dict(users[target_cc])
        u_clean["favoris"] = [f for f in u_clean.get("favoris", []) if f != held_out]
        user_vec = _build_user_profile_vec(u_clean, train_target, prod_map)
        content_scores = []
        for pcode, prod in prod_map.items():
            if pcode in train_target:
                continue
            p_vec = {f: 1.0 for f in _product_features(prod)}
            sim = _cosine_similarity(user_vec, p_vec)
            if sim > 0:
                content_scores.append((pcode, sim))
        content_top = [p for p, _ in sorted(content_scores, key=lambda x: x[1], reverse=True)[:k]]
        stats["contenu"]["total_ms"] += (time.perf_counter() - t1) * 1000
        ct_hit = held_out in content_top
        stats["contenu"]["hits"] += int(ct_hit)
        stats["contenu"]["recommended_unique"].update(content_top)
        stats["contenu"]["details"].append({
            "client_code": target_cc, "prenom": users[target_cc]["prenom"],
            "produit_cache": held_out, "top_k": content_top, "trouve": ct_hit,
        })

    def _summarize(name: str) -> dict:
        s = stats[name]
        return {
            "methode": name,
            "precision_at_k": round(s["hits"] / (n_eval * k), 3),
            "recall_at_k": round(s["hits"] / n_eval, 3),
            "hit_count": s["hits"],
            "clients_evalues": n_eval,
            "couverture_catalogue_pct": round(100 * len(s["recommended_unique"]) / total_catalog, 1),
            "temps_moyen_ms": round(s["total_ms"] / n_eval, 3),
            "details": s["details"],
        }

    return {
        "k": k,
        "methode_evaluation": "Leave-One-Out (dernier produit distinct masqué par cliente ayant >= 2 achats)",
        "nb_clients_evalues": n_eval,
        "taille_catalogue": total_catalog,
        "resultats": {
            "collaboratif": _summarize("collaboratif"),
            "contenu": _summarize("contenu"),
        },
        "note_methodologique": (
            "Jeu de données académique restreint : ces métriques sont réelles et reproductibles "
            "mais indicatives pour la comparaison des deux approches."
        ),
    }