"""
Démonstration CRUD complète sur la collection 'produits' de MongoDB.
Utilise un produit temporaire 'PROD-TEST' supprimé à la fin du test.
"""

import os
from pymongo import MongoClient

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGODB_DB_NAME", "zinora_db")

db = MongoClient(MONGODB_URI)[DB_NAME]
produits = db.produits

TEST_CODE = "PROD-TEST"

# Nettoyage préventif si un ancien test avait été interrompu
produits.delete_one({"code": TEST_CODE})

# 1. CREATE — Ajouter un produit
nouveau_produit = {
    "code": TEST_CODE,
    "nom": "Bracelet Test",
    "prix": 99,
    "categorie": "Bracelet",
    "stock": 5,
    "caracteristiques": {"couleur": "Dore", "style": "Moderne"},
    "occasions": ["Quotidien"],
}
produits.insert_one(nouveau_produit)
print("1. CREATE OK :", TEST_CODE, "ajouté.")

# 2. READ — Lire le produit
doc = produits.find_one({"code": TEST_CODE}, {"_id": 0, "code": 1, "nom": 1, "prix": 1, "stock": 1})
print("2. READ OK   :", doc)

# 3. UPDATE — Modifier le prix et le stock
produits.update_one(
    {"code": TEST_CODE},
    {"$set": {"prix": 115, "stock": 12}},
)
doc_modifie = produits.find_one({"code": TEST_CODE}, {"_id": 0, "code": 1, "nom": 1, "prix": 1, "stock": 1})
print("3. UPDATE OK :", doc_modifie)

# 4. DELETE — Supprimer le produit de test
res = produits.delete_one({"code": TEST_CODE})
print("4. DELETE OK : supprimés =", res.deleted_count)

# Vérification finale
print("Nombre total de produits après le test :", produits.count_documents({}))