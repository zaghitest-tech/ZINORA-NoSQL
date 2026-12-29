# ZINORA — Recommandation e-commerce basée sur les graphes

Projet académique **NoSQL (EMSI 4IIR)** — **Projet 6 : Recommandation e-commerce basée sur les graphes**.

**ZINORA** est une plateforme e-commerce marocaine de bijoux et d'accessoires (bracelets, colliers, bagues, boucles d'oreilles, ceintures de caftan, pochettes) intégrant un **moteur de recommandation intelligent et explicable** combinant **MongoDB** et **Neo4j**.

> *Problématique : Comment recommander des produits à partir des relations entre utilisateurs, achats et préférences ?*

---

## Fonctionnalités clés
1. **Recommandations personnalisées** selon les préférences et l'historique d'achats.
2. **Filtrage collaboratif** (similarité de **Jaccard** multi-sauts dans **Neo4j**).
3. **Filtrage basé sur le contenu** (similarité **cosinus** sur les attributs produits et préférences).
4. **Complete My Look** : composition d'un look assorti selon l'occasion, la couleur du caftan, le style et le budget (relations `ASSORTI_A` dans Neo4j).
5. **Recommandations explicables** : chaque suggestion explique *pourquoi* le produit est proposé.
6. **Comparaison réelle des stratégies** : `Precision@K`, `Recall@K`, couverture catalogue et temps d'exécution par validation **Leave-One-Out**.

---

## Architecture et technologies
- **Backend :** Python **FastAPI** + Pydantic + PyJWT (`scrypt` pour le hachage des mots de passe)
- **Base documentaire (source de vérité) :** **MongoDB** (`zinora_db`) via **PyMongo**
- **Base graphe (relations & recommandations) :** **Neo4j** (base dédiée `zinora`) via **Neo4j Python Driver**
- **Frontend :** React.js + Vite (CSS sur mesure aux couleurs ZINORA)

---

## Structure du projet

```text
ZINORA/
├── PROJECT_STATUS.md              # Suivi détaillé des phases et résultats mesurés
├── PHASE_0_ANALYSE.md             # Analyse initiale et besoins fonctionnels
├── README.md                      # Ce fichier
├── diagrams/                      # Diagrammes UML et modèles MongoDB / Neo4j
├── scripts/
│   ├── mongodb/
│   │   ├── seed_mongodb.py              # Insertion du jeu de données (6 collections)
│   │   ├── test_crud.py                 # Démonstration CRUD complète
│   │   └── aggregations_and_indexes.py  # $unwind, $group, $lookup, $facet, index & explain
│   └── neo4j/
│       ├── sync_mongo_to_neo4j.py       # Synchronisation idempotente MongoDB -> Neo4j
│       └── cypher_queries_demo.py       # Requêtes Cypher (Jaccard, multi-sauts, centralité)
├── backend/
│   ├── .env                       # Configuration locale (ne jamais publier sur GitHub !)
│   └── app/
│       ├── main.py                # Point d'entrée FastAPI + CORS + /api/health
│       ├── core/                  # config.py, databases.py, security.py
│       ├── models/                # schemas.py (Pydantic)
│       ├── services/              # neo4j_sync.py (synchronisation incrémentale)
│       ├── recommender/           # engine.py (collaboratif, contenu, Complete My Look, LOO)
│       └── routes/                # auth, produits, categories, shop, admin, recommendations
└── frontend/                      # Interface React + Vite (Cliente + Admin + 18/18 photos réelles)
│   └── public/images/             # Photos studio des bijoux
└── START_ZINORA.bat               # Lancement rapide Backend + Frontend + navigateur
```

---

## Prérequis
- Python `3.10+` (testé avec `3.14.5`)
- Node.js `18+` (pour le frontend React en Phase 7)
- **MongoDB Server** actif sur `mongodb://localhost:27017` (+ MongoDB Compass recommandé)
- **Neo4j Desktop 2** actif sur `bolt://127.0.0.1:7687` avec une base **`zinora`** créée

---

## Installation et lancement (Backend)

### 1. Activer l'environnement virtuel Python
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install pymongo neo4j fastapi uvicorn python-dotenv pyjwt email-validator
```

### 2. Configurer `backend/.env`
Créez un fichier `backend/.env` (ne jamais le pousser sur GitHub) :
```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB_NAME=zinora_db

NEO4J_URI=bolt://127.0.0.1:7687
NEO4J_USER=neo4j
NEO4J_DATABASE=zinora
NEO4J_PASSWORD=VOTRE_MOT_DE_PASSE_NEO4J

SECRET_KEY=UNE_CLE_SECRETE_LONGUE_ET_ALEATOIRE
ACCESS_TOKEN_EXPIRE_MINUTES=120
```

### 3. Remplir MongoDB et tester les scripts académiques
```powershell
python ..\scripts\mongodb\seed_mongodb.py
python ..\scripts\mongodb\test_crud.py
python ..\scripts\mongodb\aggregations_and_indexes.py
```

### 4. Synchroniser MongoDB → Neo4j et tester Cypher
```powershell
python ..\scripts\neo4j\sync_mongo_to_neo4j.py
python ..\scripts\neo4j\cypher_queries_demo.py
```

### 5. Lancer l'API FastAPI
```powershell
uvicorn app.main:app --reload
```

Vérifications utiles :
- État des bases : `http://127.0.0.1:8000/api/health` → `{"api":"ok","mongodb":"ok","neo4j":"ok"}`
- Documentation interactive (Swagger) : `http://127.0.0.1:8000/docs`
- Comparaison réelle des algorithmes : `http://127.0.0.1:8000/api/recommendations/compare?k=3`
- Démonstration Cold Start (`CLI-010` Aya) : `http://127.0.0.1:8000/api/recommendations/client/CLI-010`

---

## Résultats mesurés (données de démonstration)

### MongoDB — `explain("executionStats")`
Requête filtrée : `{categorie: "Bracelet", "caracteristiques.couleur": "Dore", prix: {$lte: 200}}`
- **Avant** index composé : `COLLSCAN` — **18 documents examinés** / 18 (0 clé d'index)
- **Après** index composé `idx_prod_cat_coul_prix` : `FETCH -> IXSCAN` — **1 document examiné** / 18 (1 clé d'index)

### Comparaison des recommandations (`Leave-One-Out`, `K = 3`, 9 clientes)
| Métrique | Filtrage collaboratif (Jaccard) | Filtrage basé sur le contenu (Cosinus) |
| --- | --- | --- |
| `Precision@3` | **0.296** | 0.222 |
| `Recall@3` | **0.889** (8 / 9) | 0.667 (6 / 9) |
| Couverture catalogue | 66.7 % | **77.8 %** |
| Temps moyen (Python) | **0.018 ms** | 0.146 ms |
| Cold Start (`CLI-010` Aya) | 0 recommandation | **5 recommandations expliquées** (≤ 500 DH) |

> *Note méthodologique : le jeu de données est volontairement académique (18 produits, 10 clientes). Ces résultats sont réels et reproductibles mais indicatifs.*

---

## Comptes de démonstration (environnement local uniquement)
- **Admin :** `admin@zinora.ma`
- **Cliente active (historique) :** `salma@zinora.ma` (`CLI-001`)
- **Cliente Cold Start (0 achat) :** `aya@zinora.ma` (`CLI-010`)
- Mot de passe initial défini par la variable `ZINORA_DEMO_PASSWORD` lors de l'exécution de `seed_mongodb.py` (stocké uniquement sous forme de hash `scrypt` dans MongoDB).

---

## État d'avancement
Voir [PROJECT_STATUS.md](./PROJECT_STATUS.md) — **Phases 0 à 7 terminées** (lancement en un double-clic via `START_ZINORA.bat`). Reste : tests complets (Phase 8), slides (Phase 9) et préparation soutenance (Phase 10).
