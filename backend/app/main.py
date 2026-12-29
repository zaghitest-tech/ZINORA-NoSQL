"""Point d'entrée de l'API FastAPI ZINORA."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.databases import close_connections, get_mongo_db, get_neo4j_driver
from app.routes import admin, auth, categories, produits, recommendations, shop
from app.services import neo4j_sync


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        stats = neo4j_sync.full_sync_from_mongo()
        print(f"[SYNC STARTUP] Neo4j synchronisé depuis MongoDB : {stats}")
    except Exception as exc:
        print(f"[SYNC STARTUP WARN] Neo4j non disponible au démarrage : {exc}")
    yield
    close_connections()


app = FastAPI(
    title="ZINORA API — Recommandation e-commerce (MongoDB + Neo4j)",
    version="1.0.0",
    lifespan=lifespan,
)

# Autorise le frontend React (Vite) à appeler l'API en local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(produits.router)
app.include_router(categories.router)
app.include_router(shop.router)
app.include_router(admin.router)
app.include_router(recommendations.router)


@app.get("/api/health", tags=["Système"])
def health_check():
    """Vérifie en direct l'état de MongoDB et Neo4j."""
    status = {"api": "ok", "mongodb": "error", "neo4j": "error"}
    try:
        get_mongo_db().command("ping")
        status["mongodb"] = "ok"
    except Exception as exc:
        status["mongodb_error"] = str(exc)
    try:
        get_neo4j_driver().verify_connectivity()
        status["neo4j"] = "ok"
    except Exception as exc:
        status["neo4j_error"] = str(exc)
    return status