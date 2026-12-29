# PROJECT_STATUS.md — ZINORA

## Informations générales
- **Nom du projet :** ZINORA
- **Sujet officiel (EMSI 4IIR — NoSQL) :** Projet 6 — Recommandation e-commerce basée sur les graphes
- **Problématique officielle :** *Comment recommander des produits à partir des relations entre utilisateurs, achats et préférences ?*
- **Équipe :** Binôme (2 étudiantes)
- **Emplacement du projet :** `C:\Users\hp\Desktop\06_NoSQL\projet\ZINORA`
- **Dernière mise à jour :** 2026-12-29

---

## Phase actuelle
**PHASES 0 à 10 complètes — 18/18 photos studio réelles installées, application livrée, testée et guide de soutenance prêt**

---

## Tâches terminées (Completed)

### PHASE 0 — Compréhension du projet et planification
- [x] Validation du sujet **Projet 6** (100% NoSQL — exclusion du PDF *Java Avancé*).
- [x] Définition de la problématique, de la solution ZINORA, des acteurs (**Cliente** / **Administrateur**) et des 6 fonctionnalités clés.
- [x] Création du dossier `ZINORA` et de `PHASE_0_ANALYSE.md`.

### PHASE 1 — Conception de l'application
- [x] Diagramme de cas d'utilisation (`use_case_zinora.png` / PlantUML).
- [x] Architecture générale (`architecture_zinora.png` / PlantUML).
- [x] Modèle documentaire MongoDB — 6 collections (`mongodb_model.png` / PlantUML).
- [x] Modèle graphe Neo4j — 6 types de nœuds et 8 types de relations (`neo4j_model.png` / PlantUML).
- [x] Stratégie de synchronisation incrémentale MongoDB → Neo4j.
- [x] Conception des algorithmes de recommandation et d'évaluation.

### PHASE 2 — Configuration de l'environnement
- [x] Vérification locale : **Python 3.14.5**, **pip 26.1.1**, **Node.js v24.19.0**, **npm 11.17.0**.
- [x] Vérification **MongoDB Server (`Running`)** + **MongoDB Compass** + **Neo4j Desktop 2.3.1**.
- [x] Création de l'arborescence (`backend/`, `data/`, `scripts/mongodb/`, `scripts/neo4j/`).
- [x] Configuration locale `backend/.env` (hors dépôt Git, non partagé).

### PHASE 3 — MongoDB (`zinora_db`)
- [x] Création des 6 collections : `utilisateurs`, `categories`, `produits`, `commandes`, `avis`, `paniers`.
- [x] Script reproductible `scripts/mongodb/seed_mongodb.py` :
  - `categories` : **6** | `produits` : **18** (attributs variables par catégorie) | `utilisateurs` : **11** (1 admin + 10 clientes, mots de passe hachés `scrypt`) | `commandes` : **15** (lignes imbriquées) | `avis` : **12** | `paniers` : **3**.
- [x] Test CRUD complet (`scripts/mongodb/test_crud.py`) : CREATE → READ → UPDATE → DELETE validés sur `PROD-TEST` (retour à 18 produits).
- [x] Agrégations & index composés (`scripts/mongodb/aggregations_and_indexes.py`) :
  - `$unwind` + `$group` : top produit `Collier Lina` (`PROD-004`, 4 vendus, 960 DH), suivi de `Pochette Yasmine Doree` (3 vendus, 750 DH) et `Bracelet Noor` (4 vendus, 600 DH).
  - `$lookup` : jointure `produits` ↔ `avis` (statut `Approuve` uniquement).
  - `$facet` : 15 commandes, CA total **6 950 DH**, panier moyen **463.33 DH** (`Livree`: 10 / 5 060 DH, `Validee`: 4 / 1 400 DH, `En cours`: 1 / 490 DH).
  - **`explain("executionStats")` sur `{categorie: "Bracelet", "caracteristiques.couleur": "Dore", prix: {$lte: 200}}` :**
    - AVANT index composé : `COLLSCAN`, **18 documents examinés**, 0 clé d'index, 1 résultat.
    - APRÈS index composé (`idx_prod_cat_coul_prix`) : `FETCH -> IXSCAN`, **1 document examiné**, 1 clé d'index, 1 résultat.

### PHASE 4 — Neo4j (base dédiée `zinora` dans `TP2-Neo4j`, `2026.10.2`)
- [x] Création de la base isolée `zinora` (0 impact sur les données `TP2` dans `neo4j`).
- [x] Synchronisation complète MongoDB → Neo4j (`scripts/neo4j/sync_mongo_to_neo4j.py`) :
  - **56 nœuds** : `Categorie: 6`, `Client: 10`, `Couleur: 5`, `Occasion: 5`, `Produit: 18`, `Style: 2`.
  - **198 relations** : `ADAPTE_A: 38`, `A_ACHETE: 35`, `PREFERE: 27`, `ASSORTI_A: 24`, `AIME: 20`, `APPARTIENT_A: 18`, `A_COULEUR: 18`, `A_STYLE: 18`.
- [x] Requêtes Cypher académiques (`scripts/neo4j/cypher_queries_demo.py`) : `MATCH`, `OPTIONAL MATCH`, `WITH`, `WHERE`, `UNWIND`, `COLLECT`, agrégations, multi-sauts, Jaccard, centralité, `ASSORTI_A`.
  - Clientes similaires à Salma (`CLI-001`) : **Douaa** (`0.6`), **Imane** (`0.4`), **Hajar** (`0.333`), **Ghita** (`0.143`).
  - Recommandation collaborative multi-sauts Salma : `Pochette Yasmine Doree` (score 3 : Douaa, Imane, Hajar), `Bague Kenza` (score 2 : Douaa, Imane).
  - Produit le plus central : `Bracelet Noor` (`PROD-001`, 4 clientes, 6 assortiments).

### PHASE 5 — Backend FastAPI
- [x] Environnement virtuel `backend/venv` + dépendances (`pymongo 4.20.3`, `neo4j`, `fastapi`, `uvicorn`, `python-dotenv`, `pyjwt`, `email-validator`).
- [x] Couche `core/` : `config.py`, `databases.py`, `security.py` (hachage `scrypt` + JWT `HS256`).
- [x] Schémas Pydantic : `models/schemas.py`.
- [x] Synchronisation incrémentale : `services/neo4j_sync.py`.
- [x] Routes API : `auth.py`, `produits.py`, `categories.py`, `shop.py`, `admin.py`, `recommendations.py`.
- [x] Point d'entrée `app/main.py` avec CORS pour Vite (`localhost:5173`).
- [x] Vérification live `/api/health` : `{"api":"ok","mongodb":"ok","neo4j":"ok"}`.

### PHASE 6 — Moteur de recommandation et comparaison
- [x] Implémentation dans `backend/app/recommender/engine.py` :
  - Filtrage collaboratif (Jaccard multi-sauts via Neo4j).
  - Filtrage basé sur le contenu (similarité cosinus sur attributs et préférences).
  - **Complete My Look** (assortiments `ASSORTI_A` sous contrainte de budget).
  - Explications en langage clair pour chaque recommandation.
- [x] Évaluation réelle **Leave-One-Out** (`GET /api/recommendations/compare?k=3`, 9 clientes évaluées, 18 produits) :

| Métrique | Filtrage collaboratif (Jaccard) | Filtrage basé sur le contenu (Cosinus) |
| --- | --- | --- |
| `Precision@3` | **0.296** | 0.222 |
| `Recall@3` (HitRate@3) | **0.889** (8 / 9) | 0.667 (6 / 9) |
| Couverture catalogue | 66.7 % | **77.8 %** |
| Temps moyen (éval Python) | **0.018 ms** | 0.146 ms |
| Cold Start (`CLI-010` Aya, 0 achat) | 0 résultat (Cold start) | **5 recommandations expliquées** (≤ 500 DH) |

---

## Tâches en attente (Pending)
- [x] **PHASE 7** — Frontend **React.js + Vite** créé (`index.css`, `api.js`, `ProductVisual.jsx`, `AuthModal.jsx`, `CustomerViews.jsx`, `AdminView.jsx`, `App.jsx`) + `START_ZINORA.bat` + **18/18 photos studio réelles** dans `frontend/public/images/`.
- [x] **PHASE 8** — Smoke tests API réussis (`/api/health` = all `ok`, 18 produits, 6 catégories, `Complete My Look` 2 pièces / 420 DH / reste 80 DH, `Compare K=3` : Collab `P@3 0.296 / R@3 0.889`, Contenu `P@3 0.222 / R@3 0.667`) + build production `vite build` réussi (`251 ms`, 0 erreur).
- [x] **PHASE 9 & 10** — Livrables documentaires (`README.md`, `PROJECT_STATUS.md`, `.gitignore`, `.env.example`, `SOUTENANCE_GUIDE.md` avec plan 15 min, 11 slides, scénario démo et 12 Q&A).
- [ ] Optionnel (humain) : créer le PowerPoint à partir de `SOUTENANCE_GUIDE.md`, prendre les captures d'écran de secours et répéter l'oral à deux avant la soutenance.

---

## Décisions d'architecture validées
1. **Stack 100% NoSQL + Python + React** (aucun Java, MySQL, ni Redis).
2. **MongoDB** = source de vérité (`zinora_db`) ; **Neo4j** = base graphe dédiée (`zinora`, isolée de `neo4j` TP2).
3. **Identifiants métier lisibles et communs** (`CLI-001`, `PROD-001`, `CMD-001`, `CAT-01`, `AVIS-001`).
4. **Mots de passe hachés `scrypt` + sel aléatoire**, authentification **JWT**, secrets uniquement dans `backend/.env`.
5. **Comparaison honnête et reproductible** : aucune métrique inventée ; limite de taille du jeu de données académique documentée.

---

## Points d'attention connus (Known Notes)
- **Espace disque `C:`** : seulement ~0.43 GB libre au dernier contrôle (`Get-PSDrive C`). Pensez à libérer 1–2 GB avant d'installer `node_modules` en **PHASE 7**.
- **Collection `pani` dans MongoDB Compass** : penser à supprimer la collection vide `pani` (faute de frappe avant la création de `paniers`) si ce n'est pas déjà fait.
- **Base `neo4j` (TP2)** : lors d'une première exécution avant mise à jour de `NEO4J_DATABASE`, les nœuds ZINORA avaient été écrits dans `neo4j` aux côtés des 7 nœuds `Etudiant`. Ils pourront être nettoyés proprement si souhaité (sans toucher à `Etudiant`).
- **Affichage `explain` dans `aggregations_and_indexes.py`** : la fonction `get_stages()` affiche `I -> X -> S -> C -> A -> N` au lieu de `IXSCAN` (bug d'affichage mineur `extend` sur une chaîne) ; MongoDB utilise bien `IXSCAN` (`totalDocsExamined` passé de `18` à `1`).
- **Emplacement des diagrammes** : vérifier que les 4 PNG (`use_case_zinora.png`, `architecture_zinora.png`, `mongodb_model.png`, `neo4j_model.png`) sont bien rangés dans `ZINORA/diagrams/`.

---

## Prochaine étape (Next Step)
Répéter l'oral de 15 min et réviser ensemble les concepts MongoDB / Neo4j / algorithmes avec [SOUTENANCE_GUIDE.md](./SOUTENANCE_GUIDE.md).
