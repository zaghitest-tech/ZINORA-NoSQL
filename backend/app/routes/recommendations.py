"""Routes API pour les recommandations intelligentes ZINORA."""

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_user
from app.models.schemas import CompleteLookRequest
from app.recommender import engine

router = APIRouter(prefix="/api/recommendations", tags=["Recommandations"])


@router.get("/me/collaborative")
def my_collaborative(k: int = Query(default=5, ge=1, le=10), user: dict = Depends(get_current_user)):
    return engine.collaborative_recommendations(user["code"], top_k=k)


@router.get("/me/content")
def my_content(k: int = Query(default=5, ge=1, le=10), user: dict = Depends(get_current_user)):
    return engine.content_based_recommendations(user["code"], top_k=k)


@router.get("/client/{client_code}")
def compare_for_client(client_code: str, k: int = Query(default=5, ge=1, le=10)):
    """Utile pour la démo (ex: comparer CLI-001 Salma et CLI-010 Aya Cold Start)."""
    return {
        "client_code": client_code,
        "collaboratif": engine.collaborative_recommendations(client_code, top_k=k),
        "contenu": engine.content_based_recommendations(client_code, top_k=k),
    }


@router.post("/complete-look")
def complete_look(payload: CompleteLookRequest):
    return engine.complete_my_look(
        occasion=payload.occasion,
        couleur=payload.couleur,
        style=payload.style,
        budget_max=payload.budget_max,
    )


@router.get("/compare")
def compare_strategies(k: int = Query(default=3, ge=1, le=10)):
    """Évaluation réelle Leave-One-Out : Collaboratif (Jaccard) vs Contenu (Cosinus)."""
    return engine.evaluate_and_compare(k=k)