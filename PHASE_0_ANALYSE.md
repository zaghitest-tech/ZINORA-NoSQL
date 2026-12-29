# PHASE 0 — Analyse et compréhension du projet ZINORA

## 1. Problématique
Dans une boutique e-commerce classique, les clientes ont du mal à trouver les bijoux adaptés à leurs goûts et à composer un look assorti selon leur occasion et leur budget. De plus, les recommandations sont souvent proposées sans explication.

## 2. Solution proposée
**ZINORA** est une plateforme e-commerce marocaine de bijoux et d'accessoires intégrant un **système de recommandation intelligent basé sur les graphes** (MongoDB + Neo4j) avec des explications claires.

## 3. Rôle des deux bases de données
- **MongoDB (base documentaire)** : stocke les données métier riches et variables (utilisateurs, produits aux attributs différents, catégories, commandes avec lignes imbriquées, avis, paniers) et permet les agrégations et statistiques.
- **Neo4j (base graphe)** : modélise les relations entre clientes, produits, couleurs, styles et occasions pour générer les recommandations, calculer les similarités et expliquer les résultats.

## 4. Acteurs et besoins fonctionnels
### Cliente
- S'inscrire, se connecter, se déconnecter et gérer son profil / ses préférences.
- Consulter, rechercher et filtrer le catalogue, voir le détail d'un produit.
- Gérer ses favoris, son panier, passer une commande et consulter son historique.
- Laisser un avis sur un produit.
- Consulter les recommandations personnalisées, utiliser **Complete My Look** et lire l'explication de chaque recommandation.

### Administrateur
- Se connecter / se déconnecter.
- Gérer les produits (CRUD), les catégories (CRUD), les clientes, les commandes et les avis.
- Gérer les relations d'assortiment entre produits (`ASSORTI_A`).
- Consulter les statistiques (tableau de bord) et comparer les stratégies de recommandation.

## 5. Les 6 fonctionnalités clés
1. **Recommandations personnalisées** (préférences + historique).
2. **Filtrage collaboratif** (clientes au comportement similaire).
3. **Filtrage basé sur le contenu** (caractéristiques du produit).
4. **Complete My Look** (occasion + couleur du caftan + style + budget).
5. **Recommandations explicables** (« Pourquoi ce produit ? »).
6. **Comparaison des algorithmes** (qualité avec Precision@K / Recall@K et temps d'exécution).

## 6. Besoins non fonctionnels
- **Sécurité** : mots de passe hachés (jamais en clair), identifiants DB dans `.env`.
- **Performance** : index composés dans MongoDB (`explain("executionStats")`) et requêtes Cypher efficaces dans Neo4j.
- **Ergonomie** : interface claire, moderne et responsive (beige, blanc cassé, doré, rose poudré).
- **Maintenabilité** : code Python / React structuré, clair et explicable en soutenance.