"""
Script de remplissage initial (seed) de MongoDB pour ZINORA.
Sûr à relancer : utilise upsert par 'code' pour éviter les doublons.
"""

import hashlib
import os
from datetime import datetime, timezone
from pymongo import MongoClient

# 1. Connexion à MongoDB (via variable d'environnement ou valeur locale par défaut)
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGODB_DB_NAME", "zinora_db")

client = MongoClient(MONGODB_URI)
db = client[DB_NAME]


def hash_password(password: str) -> str:
    """Hache un mot de passe avec scrypt + sel aléatoire (jamais en clair)."""
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def now_utc(year: int, month: int, day: int) -> datetime:
    return datetime(year, month, day, 12, 0, tzinfo=timezone.utc)


def upsert_many(collection, docs, key="code"):
    """Insère ou met à jour chaque document selon son identifiant métier."""
    for doc in docs:
        collection.replace_one({key: doc[key]}, doc, upsert=True)


# 2. Catégories (6)
categories = [
    {"code": "CAT-01", "nom": "Bracelet", "description": "Bracelets marocains traditionnels et modernes"},
    {"code": "CAT-02", "nom": "Collier", "description": "Colliers fins, ras-de-cou et colliers de caftan"},
    {"code": "CAT-03", "nom": "Bague", "description": "Bagues ornées de pierres ou motifs géométriques"},
    {"code": "CAT-04", "nom": "Boucles d'oreilles", "description": "Boucles pendantes, créoles et puces"},
    {"code": "CAT-05", "nom": "Ceinture caftan", "description": "Mdamma et ceintures pour tenues marocaines"},
    {"code": "CAT-06", "nom": "Sac", "description": "Pochettes et sacs artisanaux assortis"},
]

# 3. Produits (18) — caractéristiques VARIABLES selon la catégorie !
produits = [
    # Bracelets
    {
        "code": "PROD-001", "nom": "Bracelet Noor", "prix": 150, "categorie": "Bracelet", "stock": 20,
        "description": "Bracelet doré délicat inspiré des motifs fassis.",
        "image_url": "/images/bracelet-noor.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Acier inoxydable", "style": "Traditionnel", "diametre_cm": 6, "fermoir": "Mousqueton"},
        "occasions": ["Mariage", "Fiancailles", "Soiree"],
    },
    {
        "code": "PROD-002", "nom": "Bracelet Perle Atlas", "prix": 180, "categorie": "Bracelet", "stock": 15,
        "description": "Bracelet moderne argenté orné de perles blanches.",
        "image_url": "/images/bracelet-atlas.jpg",
        "caracteristiques": {"couleur": "Argente", "matiere": "Argent 925", "style": "Moderne", "diametre_cm": 5.8, "fermoir": "T-bar"},
        "occasions": ["Quotidien", "Soiree"],
    },
    {
        "code": "PROD-003", "nom": "Manchette Soltana", "prix": 220, "categorie": "Bracelet", "stock": 12,
        "description": "Manchette dorée ciselée pour grandes occasions.",
        "image_url": "/images/manchette-soltana.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Laiton dore", "style": "Traditionnel", "diametre_cm": 6.2, "fermoir": "Ouvert"},
        "occasions": ["Mariage", "Ceremonie"],
    },
    # Colliers
    {
        "code": "PROD-004", "nom": "Collier Lina", "prix": 240, "categorie": "Collier", "stock": 18,
        "description": "Collier doré raffiné pensé pour accompagner un caftan.",
        "image_url": "/images/collier-lina.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Acier inoxydable", "style": "Traditionnel", "longueur_cm": 45, "pendentif": "Goutte filigrane"},
        "occasions": ["Mariage", "Fiancailles"],
    },
    {
        "code": "PROD-005", "nom": "Collier Emeraude Fes", "prix": 280, "categorie": "Collier", "stock": 10,
        "description": "Collier orné d'une pierre vert émeraude et finition dorée.",
        "image_url": "/images/collier-emeraude.jpg",
        "caracteristiques": {"couleur": "Vert emeraude", "matiere": "Plaque or", "style": "Traditionnel", "longueur_cm": 48, "pendentif": "Pierre emeraude"},
        "occasions": ["Mariage", "Soiree"],
    },
    {
        "code": "PROD-006", "nom": "Collier Rose Nacree", "prix": 190, "categorie": "Collier", "stock": 22,
        "description": "Collier fin moderne aux reflets rose poudré.",
        "image_url": "/images/collier-rose.jpg",
        "caracteristiques": {"couleur": "Rose poudre", "matiere": "Acier inoxydable", "style": "Moderne", "longueur_cm": 42, "pendentif": "Perle nacree"},
        "occasions": ["Quotidien", "Fiancailles"],
    },
    # Bagues
    {
        "code": "PROD-007", "nom": "Bague Kenza", "prix": 120, "categorie": "Bague", "stock": 25,
        "description": "Bague dorée traditionnelle ajourée.",
        "image_url": "/images/bague-kenza.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Plaque or", "style": "Traditionnel", "taille": 54, "pierre": "Zircon blanc"},
        "occasions": ["Mariage", "Fiancailles"],
    },
    {
        "code": "PROD-008", "nom": "Bague Zayna Emeraude", "prix": 160, "categorie": "Bague", "stock": 14,
        "description": "Bague royale à pierre vert émeraude.",
        "image_url": "/images/bague-zayna.jpg",
        "caracteristiques": {"couleur": "Vert emeraude", "matiere": "Plaque or", "style": "Traditionnel", "taille": 56, "pierre": "Emeraude synthetique"},
        "occasions": ["Mariage", "Soiree"],
    },
    {
        "code": "PROD-009", "nom": "Bague Minimal Argent", "prix": 130, "categorie": "Bague", "stock": 30,
        "description": "Bague fine géométrique au style épuré.",
        "image_url": "/images/bague-minimal.jpg",
        "caracteristiques": {"couleur": "Argente", "matiere": "Argent 925", "style": "Moderne", "taille": 52, "pierre": "Aucune"},
        "occasions": ["Quotidien"],
    },
    # Boucles d'oreilles
    {
        "code": "PROD-010", "nom": "Boucles Amira Dorees", "prix": 110, "categorie": "Boucles d'oreilles", "stock": 24,
        "description": "Boucles pendantes dorées légères pour caftan.",
        "image_url": "/images/boucles-amira.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Acier inoxydable", "style": "Traditionnel", "type_attache": "Crochet", "poids_g": 8},
        "occasions": ["Mariage", "Soiree", "Fiancailles"],
    },
    {
        "code": "PROD-011", "nom": "Boucles Fleur Rose", "prix": 95, "categorie": "Boucles d'oreilles", "stock": 28,
        "description": "Boucles modernes délicates couleur rose poudré.",
        "image_url": "/images/boucles-rose.jpg",
        "caracteristiques": {"couleur": "Rose poudre", "matiere": "Resine et laiton", "style": "Moderne", "type_attache": "Puce", "poids_g": 5},
        "occasions": ["Quotidien", "Fiancailles"],
    },
    {
        "code": "PROD-012", "nom": "Boucles Sultan Emeraude", "prix": 140, "categorie": "Boucles d'oreilles", "stock": 16,
        "description": "Boucles traditionnelles vert émeraude à effet chandelier.",
        "image_url": "/images/boucles-emeraude.jpg",
        "caracteristiques": {"couleur": "Vert emeraude", "matiere": "Plaque or", "style": "Traditionnel", "type_attache": "Crochet", "poids_g": 11},
        "occasions": ["Mariage", "Ceremonie"],
    },
    # Ceintures caftan
    {
        "code": "PROD-013", "nom": "Mdamma Doree Royale", "prix": 320, "categorie": "Ceinture caftan", "stock": 8,
        "description": "Ceinture de caftan dorée ciselée à la main.",
        "image_url": "/images/mdamma-doree.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Laiton dore", "style": "Traditionnel", "longueur_cm": 95, "largeur_cm": 5, "reglable": True},
        "occasions": ["Mariage", "Ceremonie"],
    },
    {
        "code": "PROD-014", "nom": "Mdamma Emeraude", "prix": 350, "categorie": "Ceinture caftan", "stock": 7,
        "description": "Ceinture caftan sertie de cristaux vert émeraude.",
        "image_url": "/images/mdamma-emeraude.jpg",
        "caracteristiques": {"couleur": "Vert emeraude", "matiere": "Metal dore et cristaux", "style": "Traditionnel", "longueur_cm": 95, "largeur_cm": 5.5, "reglable": True},
        "occasions": ["Mariage", "Ceremonie"],
    },
    {
        "code": "PROD-015", "nom": "Mdamma Argentee Chic", "prix": 300, "categorie": "Ceinture caftan", "stock": 9,
        "description": "Ceinture argentée fine pour takchita et caftan.",
        "image_url": "/images/mdamma-argentee.jpg",
        "caracteristiques": {"couleur": "Argente", "matiere": "Metal argente", "style": "Traditionnel", "longueur_cm": 92, "largeur_cm": 4.5, "reglable": True},
        "occasions": ["Mariage", "Soiree"],
    },
    # Sacs / Pochettes
    {
        "code": "PROD-016", "nom": "Pochette Yasmine Doree", "prix": 250, "categorie": "Sac", "stock": 10,
        "description": "Pochette brodée dorée idéale pour un mariage.",
        "image_url": "/images/pochette-yasmine.jpg",
        "caracteristiques": {"couleur": "Dore", "matiere": "Cuir et broderie", "style": "Traditionnel", "largeur_cm": 25, "hauteur_cm": 15, "bandouliere": True},
        "occasions": ["Mariage", "Soiree", "Ceremonie"],
    },
    {
        "code": "PROD-017", "nom": "Pochette Velours Rose", "prix": 220, "categorie": "Sac", "stock": 14,
        "description": "Pochette douce en velours rose poudré.",
        "image_url": "/images/pochette-rose.jpg",
        "caracteristiques": {"couleur": "Rose poudre", "matiere": "Velours", "style": "Moderne", "largeur_cm": 22, "hauteur_cm": 14, "bandouliere": True},
        "occasions": ["Soiree", "Fiancailles"],
    },
    {
        "code": "PROD-018", "nom": "Sac Soiree Noir", "prix": 270, "categorie": "Sac", "stock": 11,
        "description": "Sac structuré noir à fermoir discret argenté.",
        "image_url": "/images/sac-noir.jpg",
        "caracteristiques": {"couleur": "Noir", "matiere": "Similicuir", "style": "Moderne", "largeur_cm": 24, "hauteur_cm": 16, "bandouliere": True},
        "occasions": ["Soiree", "Quotidien"],
    },
]

# Index pratique code -> produit pour calculer les totaux des commandes automatiquement
prod_map = {p["code"]: p for p in produits}

# 4. Utilisateurs (1 admin + 10 clientes) — mot de passe démo haché (à définir via env en prod)
DEMO_PWD = os.getenv("ZINORA_DEMO_PASSWORD", "ZinoraDemo2026!")

utilisateurs = [
    {
        "code": "ADM-001", "nom": "Admin", "prenom": "Zinora", "email": "admin@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "admin", "ville": "Casablanca",
        "preferences": {"styles": [], "couleurs": [], "matieres": [], "budget_max": 0},
        "favoris": [], "date_inscription": now_utc(2026, 10, 1),
    },
    {
        "code": "CLI-001", "nom": "Benali", "prenom": "Salma", "email": "salma@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Casablanca",
        "preferences": {"styles": ["Traditionnel"], "couleurs": ["Dore", "Vert emeraude"], "matieres": ["Acier inoxydable"], "budget_max": 500},
        "favoris": ["PROD-001", "PROD-010"], "date_inscription": now_utc(2026, 10, 10),
    },
    {
        "code": "CLI-002", "nom": "El Idrissi", "prenom": "Douaa", "email": "douaa@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Rabat",
        "preferences": {"styles": ["Traditionnel"], "couleurs": ["Dore", "Vert emeraude"], "matieres": ["Plaque or"], "budget_max": 600},
        "favoris": ["PROD-004", "PROD-007"], "date_inscription": now_utc(2026, 10, 12),
    },
    {
        "code": "CLI-003", "nom": "Tazi", "prenom": "Imane", "email": "imane@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Casablanca",
        "preferences": {"styles": ["Traditionnel"], "couleurs": ["Dore"], "matieres": ["Acier inoxydable"], "budget_max": 550},
        "favoris": ["PROD-001", "PROD-016"], "date_inscription": now_utc(2026, 10, 15),
    },
    {
        "code": "CLI-004", "nom": "Berrada", "prenom": "Ghita", "email": "ghita@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Fes",
        "preferences": {"styles": ["Traditionnel"], "couleurs": ["Vert emeraude", "Dore"], "matieres": ["Laiton dore"], "budget_max": 700},
        "favoris": ["PROD-005", "PROD-014"], "date_inscription": now_utc(2026, 10, 18),
    },
    {
        "code": "CLI-005", "nom": "Alami", "prenom": "Kenza", "email": "kenza@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Marrakech",
        "preferences": {"styles": ["Moderne"], "couleurs": ["Rose poudre", "Argente"], "matieres": ["Argent 925"], "budget_max": 400},
        "favoris": ["PROD-006", "PROD-011"], "date_inscription": now_utc(2026, 10, 20),
    },
    {
        "code": "CLI-006", "nom": "Chraibi", "prenom": "Meriem", "email": "meriem@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Tanger",
        "preferences": {"styles": ["Moderne"], "couleurs": ["Rose poudre"], "matieres": ["Velours"], "budget_max": 450},
        "favoris": ["PROD-017", "PROD-006"], "date_inscription": now_utc(2026, 10, 22),
    },
    {
        "code": "CLI-007", "nom": "Mansouri", "prenom": "Yasmine", "email": "yasmine@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Casablanca",
        "preferences": {"styles": ["Moderne"], "couleurs": ["Argente", "Noir"], "matieres": ["Argent 925"], "budget_max": 500},
        "favoris": ["PROD-002", "PROD-009"], "date_inscription": now_utc(2026, 10, 25),
    },
    {
        "code": "CLI-008", "nom": "Naciri", "prenom": "Hajar", "email": "hajar@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Fes",
        "preferences": {"styles": ["Traditionnel"], "couleurs": ["Dore"], "matieres": ["Laiton dore"], "budget_max": 650},
        "favoris": ["PROD-003", "PROD-013"], "date_inscription": now_utc(2026, 11, 1),
    },
    {
        "code": "CLI-009", "nom": "Bennani", "prenom": "Lina", "email": "lina@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Rabat",
        "preferences": {"styles": ["Moderne"], "couleurs": ["Noir", "Argente"], "matieres": ["Similicuir"], "budget_max": 450},
        "favoris": ["PROD-018"], "date_inscription": now_utc(2026, 11, 5),
    },
    # Cliente sans commande (pour tester le "cold start" en Phase 6 !)
    {
        "code": "CLI-010", "nom": "Zouhair", "prenom": "Aya", "email": "aya@zinora.ma",
        "mot_de_passe_hash": hash_password(DEMO_PWD), "role": "cliente", "ville": "Marrakech",
        "preferences": {"styles": ["Traditionnel"], "couleurs": ["Vert emeraude", "Dore"], "matieres": ["Plaque or"], "budget_max": 500},
        "favoris": [], "date_inscription": now_utc(2026, 12, 20),
    },
]


def make_order(code, client_code, date_dt, statut, items):
    """Construit une commande avec lignes imbriquées et total calculé automatiquement."""
    lignes = []
    total = 0
    for prod_code, qty in items:
        p = prod_map[prod_code]
        lignes.append({
            "produit_code": prod_code,
            "nom_produit": p["nom"],
            "quantite": qty,
            "prix_unitaire": p["prix"],
        })
        total += p["prix"] * qty
    return {
        "code": code,
        "client_code": client_code,
        "date_commande": date_dt,
        "statut": statut,
        "lignes": lignes,
        "total": total,
    }


# 5. Commandes (15) — motifs d'achats réalistes pour le filtrage collaboratif
commandes = [
    make_order("CMD-001", "CLI-001", now_utc(2026, 11, 10), "Livree", [("PROD-001", 1), ("PROD-004", 1)]),
    make_order("CMD-002", "CLI-002", now_utc(2026, 11, 11), "Livree", [("PROD-001", 1), ("PROD-004", 1), ("PROD-007", 1)]),
    make_order("CMD-003", "CLI-002", now_utc(2026, 11, 20), "Livree", [("PROD-010", 1), ("PROD-016", 1)]),
    make_order("CMD-004", "CLI-003", now_utc(2026, 11, 14), "Livree", [("PROD-001", 1), ("PROD-004", 1), ("PROD-007", 1), ("PROD-016", 1)]),
    make_order("CMD-005", "CLI-004", now_utc(2026, 11, 16), "Livree", [("PROD-005", 1), ("PROD-008", 1), ("PROD-012", 1)]),
    make_order("CMD-006", "CLI-004", now_utc(2026, 12, 1),  "Validee", [("PROD-014", 1), ("PROD-001", 1)]),
    make_order("CMD-007", "CLI-005", now_utc(2026, 11, 18), "Livree", [("PROD-006", 1), ("PROD-011", 1), ("PROD-002", 1)]),
    make_order("CMD-008", "CLI-006", now_utc(2026, 11, 21), "Livree", [("PROD-006", 1), ("PROD-011", 1), ("PROD-017", 1)]),
    make_order("CMD-009", "CLI-007", now_utc(2026, 11, 23), "Livree", [("PROD-002", 1), ("PROD-009", 2)]),
    make_order("CMD-010", "CLI-007", now_utc(2026, 12, 5),  "Validee", [("PROD-015", 1), ("PROD-018", 1)]),
    make_order("CMD-011", "CLI-008", now_utc(2026, 11, 25), "Livree", [("PROD-003", 1), ("PROD-013", 1), ("PROD-010", 1)]),
    make_order("CMD-012", "CLI-008", now_utc(2026, 12, 8),  "En cours", [("PROD-004", 1), ("PROD-016", 1)]),
    make_order("CMD-013", "CLI-009", now_utc(2026, 11, 27), "Livree", [("PROD-009", 1), ("PROD-018", 1)]),
    make_order("CMD-014", "CLI-001", now_utc(2026, 12, 10), "Validee", [("PROD-010", 1)]),
    make_order("CMD-015", "CLI-005", now_utc(2026, 12, 12), "Validee", [("PROD-017", 1)]),
]

# 6. Avis clients (12)
avis = [
    {"code": "AVIS-001", "produit_code": "PROD-001", "client_code": "CLI-001", "note": 5, "commentaire": "Très élégant avec mon caftan vert !", "statut": "Approuve", "date_avis": now_utc(2026, 11, 15)},
    {"code": "AVIS-002", "produit_code": "PROD-004", "client_code": "CLI-001", "note": 5, "commentaire": "Superbe finition dorée.", "statut": "Approuve", "date_avis": now_utc(2026, 11, 16)},
    {"code": "AVIS-003", "produit_code": "PROD-007", "client_code": "CLI-002", "note": 4, "commentaire": "Jolie bague, conforme aux photos.", "statut": "Approuve", "date_avis": now_utc(2026, 11, 18)},
    {"code": "AVIS-004", "produit_code": "PROD-016", "client_code": "CLI-003", "note": 5, "commentaire": "Pochette magnifique pour un mariage.", "statut": "Approuve", "date_avis": now_utc(2026, 11, 22)},
    {"code": "AVIS-005", "produit_code": "PROD-005", "client_code": "CLI-004", "note": 5, "commentaire": "Le vert émeraude est sublime !", "statut": "Approuve", "date_avis": now_utc(2026, 11, 25)},
    {"code": "AVIS-006", "produit_code": "PROD-008", "client_code": "CLI-004", "note": 4, "commentaire": "Très belle bague royale.", "statut": "Approuve", "date_avis": now_utc(2026, 11, 26)},
    {"code": "AVIS-007", "produit_code": "PROD-006", "client_code": "CLI-005", "note": 5, "commentaire": "Couleur rose poudré très douce.", "statut": "Approuve", "date_avis": now_utc(2026, 11, 28)},
    {"code": "AVIS-008", "produit_code": "PROD-011", "client_code": "CLI-006", "note": 4, "commentaire": "Légères et faciles à porter.", "statut": "Approuve", "date_avis": now_utc(2026, 12, 1)},
    {"code": "AVIS-009", "produit_code": "PROD-002", "client_code": "CLI-007", "note": 4, "commentaire": "Beau design moderne.", "statut": "Approuve", "date_avis": now_utc(2026, 12, 2)},
    {"code": "AVIS-010", "produit_code": "PROD-013", "client_code": "CLI-008", "note": 5, "commentaire": "La mdamma brille magnifiquement.", "statut": "Approuve", "date_avis": now_utc(2026, 12, 3)},
    {"code": "AVIS-011", "produit_code": "PROD-018", "client_code": "CLI-009", "note": 4, "commentaire": "Pratique et classe pour le soir.", "statut": "Approuve", "date_avis": now_utc(2026, 12, 4)},
    {"code": "AVIS-012", "produit_code": "PROD-010", "client_code": "CLI-002", "note": 5, "commentaire": "Assorties parfaitement au Bracelet Noor.", "statut": "En attente", "date_avis": now_utc(2026, 12, 6)},
]

# 7. Paniers actifs (3)
paniers = [
    {
        "client_code": "CLI-001",
        "articles": [{"produit_code": "PROD-016", "quantite": 1, "prix_unitaire": 250}],
        "date_modification": now_utc(2026, 12, 28),
    },
    {
        "client_code": "CLI-006",
        "articles": [{"produit_code": "PROD-002", "quantite": 1, "prix_unitaire": 180}],
        "date_modification": now_utc(2026, 12, 28),
    },
    {
        "client_code": "CLI-010",
        "articles": [
            {"produit_code": "PROD-005", "quantite": 1, "prix_unitaire": 280},
            {"produit_code": "PROD-012", "quantite": 1, "prix_unitaire": 140},
        ],
        "date_modification": now_utc(2026, 12, 28),
    },
]

# Exécution des insertions
upsert_many(db.categories, categories, key="code")
upsert_many(db.produits, produits, key="code")
upsert_many(db.utilisateurs, utilisateurs, key="code")
upsert_many(db.commandes, commandes, key="code")
upsert_many(db.avis, avis, key="code")
upsert_many(db.paniers, paniers, key="client_code")

print("=== Remplissage MongoDB ZINORA terminé ===")
for name in ["categories", "produits", "utilisateurs", "commandes", "avis", "paniers"]:
    print(f"- {name}: {db[name].count_documents({})} documents")