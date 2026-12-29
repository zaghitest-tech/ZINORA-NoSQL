"""Connexions centralisées à MongoDB et Neo4j."""

from pymongo import MongoClient
from neo4j import GraphDatabase
from app.core import config

_mongo_client = None
_neo4j_driver = None


def get_mongo_db():
    """Retourne l'instance de la base MongoDB zinora_db."""
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = MongoClient(config.MONGODB_URI)
    return _mongo_client[config.MONGODB_DB_NAME]


def get_neo4j_driver():
    """Retourne le driver Neo4j (singleton)."""
    global _neo4j_driver
    if _neo4j_driver is None:
        _neo4j_driver = GraphDatabase.driver(
            config.NEO4J_URI,
            auth=(config.NEO4J_USER, config.NEO4J_PASSWORD),
        )
    return _neo4j_driver


def get_neo4j_session():
    """Ouvre une session Neo4j sur la base dédiée 'zinora'."""
    return get_neo4j_driver().session(database=config.NEO4J_DATABASE)


def close_connections():
    """Ferme proprement les connexions à l'arrêt du serveur."""
    global _mongo_client, _neo4j_driver
    if _mongo_client is not None:
        _mongo_client.close()
        _mongo_client = None
    if _neo4j_driver is not None:
        _neo4j_driver.close()
        _neo4j_driver = None