# Guide de Soutenance — ZINORA (15 minutes)

**Sujet officiel (EMSI 4IIR — NoSQL) :** Projet 6 — Recommandation e-commerce basée sur les graphes  
**Problématique :** *Comment recommander des produits à partir des relations entre utilisateurs, achats et préférences ?*  
**Équipe :** Binôme (Membre A & Membre B — *chaque étudiante doit pouvoir répondre sur l'ensemble du projet*)

---

## 1. Chronométrage de la présentation (15 min)

| Temps | Partie | Qui présente ? | Support / Action |
| --- | --- | --- | --- |
| **0:00 – 1:30** | Introduction, problématique & solution ZINORA | Membre A | Slides 1–2 |
| **1:30 – 3:00** | Cas d'utilisation & architecture générale (React ↔ FastAPI ↔ MongoDB + Neo4j) | Membre B | Slides 3–4 (`use_case_zinora.png`, `architecture_zinora.png`) |
| **3:00 – 5:30** | Modèle documentaire **MongoDB** (attributs variables, lignes imbriquées, `$unwind`, `$group`, `$lookup`, `$facet`, index & `explain`) | Membre A | Slides 5–6 (`mongodb_model.png` + preuve `COLLSCAN` → `IXSCAN`) |
| **5:30 – 8:00** | Modèle graphe **Neo4j** (nœuds, relations, Cypher, Jaccard, multi-sauts, centralité, `ASSORTI_A`) & synchronisation | Membre B | Slides 7–8 (`neo4j_model.png` + graphe visuel de `CLI-001`) |
| **8:00 – 10:00** | Stratégies de recommandation & comparaison réelle (`Precision@3`, `Recall@3`, Cold Start) | Membre A + B | Slide 9 (tableau Leave-One-Out réel) |
| **10:00 – 14:00** | **Démonstration en direct** | Membre A + B | Application `http://localhost:5173/` + `/api/health` |
| **14:00 – 15:00** | Limites, pistes d'amélioration & conclusion | Membre A | Slides 10–11 |

---

## 2. Plan des slides PowerPoint (11 slides prêtes à copier)

1. **Slide 1 — Titre :** *ZINORA — Plateforme e-commerce intelligente de bijoux et accessoires marocains (Projet 6 : Recommandation basée sur les graphes)* · Noms du binôme · EMSI 4IIR.
2. **Slide 2 — Problématique & Objectif :** Difficulté de choix et d'assortiment d'un look marocain (caftan, occasion, budget), absence d'explication dans les sites classiques → Solution ZINORA (personnalisé, *Complete My Look*, explicable, comparé).
3. **Slide 3 — Diagramme de cas d'utilisation :** Insérer `use_case_zinora.png` (rappel : MongoDB et Neo4j ne sont pas des acteurs).
4. **Slide 4 — Architecture technique :** Insérer `architecture_zinora.png` (React + Vite → FastAPI/Pydantic → MongoDB + Neo4j ; sécurité `scrypt` + JWT + `.env`).
5. **Slide 5 — Modèle MongoDB :** Insérer `mongodb_model.png` + montrer un exemple côte à côte **Bracelet** (`diametre_cm`, `fermoir`) vs **Pochette** (`largeur_cm`, `hauteur_cm`, `bandouliere`) + `commandes.lignes` imbriquées.
6. **Slide 6 — Agrégations & Performance MongoDB :**
   - `$unwind` + `$group` → Top produit : **Collier Lina (960 DH, 4 vendus)**, **Pochette Yasmine Doree (750 DH)**, **Bracelet Noor (600 DH)**.
   - `$facet` → **15 commandes**, CA total **6 950 DH**, panier moyen **463.33 DH**.
   - `$lookup` → note moyenne des avis `Approuve` uniquement.
   - `explain("executionStats")` sur `{categorie:"Bracelet", "caracteristiques.couleur":"Dore", prix:{$lte:200}}` :
     - **AVANT** index composé : `COLLSCAN` — **18 documents examinés / 18** (`0` clé).
     - **APRÈS** `idx_prod_cat_coul_prix` : `FETCH -> IXSCAN` — **1 document examiné / 18** (`1` clé).
7. **Slide 7 — Modèle Neo4j :** Insérer `neo4j_model.png` + chiffres réels de la base dédiée `zinora` : **56 nœuds** (`Produit: 18`, `Client: 10`, `Categorie: 6`, `Couleur: 5`, `Occasion: 5`, `Style: 2`) et **198 relations** (`ADAPTE_A: 38`, `A_ACHETE: 35`, `PREFERE: 27`, `ASSORTI_A: 24`, `AIME: 20`, `APPARTIENT_A: 18`, `A_COULEUR: 18`, `A_STYLE: 18`).
8. **Slide 8 — Requêtes Cypher & Synchronisation :**
   - Sync : MongoDB d'abord (source de vérité), puis Neo4j via identifiants communs (`CLI-001`, `PROD-001`).
   - Similarité de Jaccard pour Salma (`CLI-001`) : **Douaa `0.6`**, **Imane `0.4`**, **Hajar `0.333`**, **Ghita `0.143`**.
   - Recommandation multi-sauts : **Pochette Yasmine Doree** (score 3), **Bague Kenza** (score 2).
   - Centralité : **Bracelet Noor** (4 clientes, 6 assortiments).
   - Ajouter une capture d'écran du graphe Neo4j Desktop (`MATCH (c:Client {code:'CLI-001'})-[r]-(n) RETURN c, r, n`).
9. **Slide 9 — Comparaison des deux algorithmes (`Leave-One-Out`, `K = 3`, 9 clientes) :**

| Métrique | Filtrage collaboratif (Jaccard) | Filtrage basé sur le contenu (Cosinus) |
| --- | --- | --- |
| `Precision@3` | **0.296** | 0.222 |
| `Recall@3` (HitRate@3) | **0.889** (`8 / 9`) | 0.667 (`6 / 9`) |
| Couverture catalogue | 66.7 % | **77.8 %** |
| Temps moyen (éval Python) | **0.018 ms** | 0.146 ms |
| Cold Start (`CLI-010` Aya, 0 achat) | ❌ 0 résultat | ✅ **5 recommandations expliquées** (≤ 500 DH) |

   *Message clé :* les deux approches sont complémentaires — le collaboratif est plus précis quand l'historique existe, le contenu résout le Cold Start et offre une meilleure couverture.
10. **Slide 10 — Pourquoi NoSQL ? Limites & pistes :**
    - Limites honnêtes : synchronisation double-base sans transaction ACID distribuée unique, complexité d'exploitation de 2 SGBD, petit jeu de données académique (métriques indicatives), pas de paiement réel.
    - Pistes : recommandation hybride pondérée, détection de communautés (GDS Louvain), déploiement cloud, dataset réel plus large.
11. **Slide 11 — Conclusion & Merci :** Ce que chaque base apporte + ouverture aux questions.

---

## 3. Scénario de démonstration en direct (4 minutes)

**Avant de passer devant le jury :**
- Vérifier que **MongoDB**, **`TP2-Neo4j`** (base `zinora`) sont démarrés.
- Double-cliquer **`START_ZINORA.bat`**.
- Vérifier **`http://127.0.0.1:8000/api/health`** → `{"api":"ok","mongodb":"ok","neo4j":"ok"}`.
- Préparer des **captures d'écran de secours** (Accueil, Catalogue, Pour Vous Salma + Aya, Complete My Look, Comparaison, Admin Dashboard, Graphe Neo4j Desktop).

**Parcours de la démo :**
1. **Accueil → Catalogue** : filtrer par `Vert emeraude` / `Mariage`.
2. **Détails d'un produit** (`Bracelet Noor` vs `Pochette Yasmine Doree`) : montrer les **attributs variables MongoDB** et **« Souvent assorti avec » (Neo4j `ASSORTI_A`)**.
3. **Pour Vous** :
   - Sélectionner **Salma (`CLI-001`)** → montrer les clientes similaires (Jaccard) et les explications *« Pourquoi ? »*.
   - Basculer sur **Aya (`CLI-010`)** → **moment fort :** Collaboratif = *Cold start (0 résultat)*, Contenu = **5 recommandations expliquées ≤ 500 DH** !
4. **Complete My Look** : `Mariage` + `Vert emeraude` + `Traditionnel` + `500 DH` → montrer la parure assortie et le budget respecté.
5. **Comparaison** : montrer le tableau `Leave-One-Out` (`Precision@3`, `Recall@3`, couverture).
6. **Connexion `admin@zinora.ma`** → **Tableau de bord** (`$facet`, `$unwind`, `$group`) + montrer un ajout `ASSORTI_A` ou CRUD produit synchronisé.

---

## 4. Questions individuelles probables du professeur (et réponses courtes)

1. **Pourquoi utiliser MongoDB ET Neo4j au lieu d'une seule base ?**  
   *MongoDB gère très bien les documents métier variables (produits hétérogènes, commandes imbriquées, avis) et les agrégations (`$facet`, `$group`). Neo4j gère naturellement les relations multi-sauts, le calcul de similarité de Jaccard et l'explication par chemin.*
2. **Qu'est-ce qu'une base relationnelle (MySQL) aurait rendu plus difficile ?**  
   *Deux points : 1) les caractéristiques différentes entre bracelet, bague et sac auraient imposé des colonnes `NULL` ou un modèle EAV complexe ; 2) les traversées multi-sauts (`Client → Produit ← Client → Produit`) auraient demandé plusieurs `JOIN` et requêtes récursives moins lisibles et moins naturelles qu'en Cypher.*
3. **Pourquoi avoir imbriqué `lignes` dans `commandes` et séparé `avis` ?**  
   *Les lignes d'une commande sont toujours lues avec la commande et figent `prix_unitaire` au moment de l'achat. Les avis sont séparés car un produit populaire peut en recevoir un grand nombre (éviter un document trop volumineux).*
4. **Pourquoi `totalDocsExamined` est passé de 18 à 1 avec `explain("executionStats")` ?**  
   *Sans index, MongoDB effectue un `COLLSCAN` (lit les 18 documents). Avec l'index composé `idx_prod_cat_coul_prix`, il fait un `IXSCAN` et lit uniquement la clé et le document correspondants (`1`). Sur un grand catalogue, le gain de temps devient massif.*
5. **Pourquoi le temps affiché après l'index était-il de 49 ms contre 5 ms avant ?**  
   *Sur seulement 18 documents, le temps brut d'une seule exécution reflète surtout le coût de première utilisation à froid (cache/planificateur juste après création de l'index). L'indicateur fiable ici est **`totalDocsExamined` (18 → 1)**.*
6. **Comment garantissez-vous la cohérence entre MongoDB et Neo4j ?**  
   *MongoDB est la source de vérité. Toute écriture (inscription, produit, favori, commande, avis approuvé ≥ 4) passe d'abord par MongoDB, puis `services/neo4j_sync.py` met à jour Neo4j via `MERGE` et les mêmes codes métier (`CLI-001`, `PROD-001`). En cas de désynchronisation, `sync_mongo_to_neo4j.py` est idempotent et reconstruit le graphe.*
7. **Expliquez la similarité de Jaccard utilisée dans le filtrage collaboratif.**  
   *$\text{Jaccard}(A, B) = \frac{|A \cap B|}{|A \cup B|}$. Exemple réel : Salma et Douaa ont 3 achats communs sur 5 produits distincts au total → $3 / 5 = 0.6$.*
8. **Expliquez la similarité cosinus du filtrage par contenu.**  
   *On transforme les goûts de la cliente (préférences + achats) et les attributs du produit (catégorie, couleur, style, matière, occasions) en vecteurs numériques, puis on mesure le cosinus de l'angle entre eux (de 0 à 1).*
9. **C'est quoi le Cold Start ? Comment le résolvez-vous ?**  
   *Pour une nouvelle cliente sans achats comme Aya (`CLI-010`), le filtrage collaboratif ne trouve aucun voisin commun (`0` résultat). Le filtrage par contenu prend le relais en utilisant ses préférences déclarées.*
10. **Pourquoi `Precision@3` est-elle plus basse que `Recall@3` dans votre tableau ?**  
    *En `Leave-One-Out`, on masque **1 seul produit** par cliente. Même si l'algorithme le trouve parfaitement dans le Top-3 (`Recall@3 = 1` pour cette cliente), les 2 autres places du Top-3 comptent comme non pertinentes au dénominateur (`1 / 3 = 0.333` max par cliente !). C'est mathématique et important à expliquer.*
11. **Comment sécurisez-vous les mots de passe et les accès DB ?**  
    *Les mots de passe utilisateurs sont hachés avec `scrypt` + sel aléatoire (jamais en clair). L'API utilise des tokens **JWT**. Les identifiants MongoDB/Neo4j sont dans `backend/.env`, exclu de Git via `.gitignore`.*
12. **Quelle est la principale limite de votre solution ?**  
    *Gérer deux bases NoSQL augmente la complexité opérationnelle (pas de transaction ACID unique distribuée entre MongoDB et Neo4j), et notre jeu de données académique (18 produits, 10 clientes) rend les métriques indicatives plutôt que statistiques à grande échelle.*
