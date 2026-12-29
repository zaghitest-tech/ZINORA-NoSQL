"""Schémas Pydantic pour valider les entrées de l'API ZINORA."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


# --- Auth & Profil ---
class RegisterRequest(BaseModel):
    nom: str = Field(..., min_length=2)
    prenom: str = Field(..., min_length=2)
    email: EmailStr
    mot_de_passe: str = Field(..., min_length=6)
    ville: str = "Casablanca"


class LoginRequest(BaseModel):
    email: EmailStr
    mot_de_passe: str


class PreferencesUpdate(BaseModel):
    styles: List[str] = []
    couleurs: List[str] = []
    matieres: List[str] = []
    budget_max: float = Field(default=500, ge=0)


class ProfileUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    ville: Optional[str] = None


# --- Catégories ---
class CategorieCreate(BaseModel):
    nom: str = Field(..., min_length=2)
    description: str = ""


class CategorieUpdate(BaseModel):
    nom: Optional[str] = None
    description: Optional[str] = None


# --- Produits (attributs variables dans 'caracteristiques') ---
class ProduitCreate(BaseModel):
    nom: str = Field(..., min_length=2)
    prix: float = Field(..., gt=0)
    categorie: str = Field(..., min_length=2)
    stock: int = Field(default=10, ge=0)
    description: str = ""
    image_url: str = ""
    caracteristiques: Dict[str, Any] = {}
    occasions: List[str] = []


class ProduitUpdate(BaseModel):
    nom: Optional[str] = None
    prix: Optional[float] = Field(default=None, gt=0)
    categorie: Optional[str] = None
    stock: Optional[int] = Field(default=None, ge=0)
    description: Optional[str] = None
    image_url: Optional[str] = None
    caracteristiques: Optional[Dict[str, Any]] = None
    occasions: Optional[List[str]] = None


# --- Panier ---
class PanierItemInput(BaseModel):
    produit_code: str
    quantite: int = Field(default=1, ge=1)


# --- Avis ---
class AvisCreate(BaseModel):
    produit_code: str
    note: int = Field(..., ge=1, le=5)
    commentaire: str = Field(..., min_length=2, max_length=500)


class AvisModeration(BaseModel):
    statut: str = Field(..., pattern="^(Approuve|Rejete|En attente)$")


# --- Commandes ---
class CommandeStatutUpdate(BaseModel):
    statut: str = Field(..., pattern="^(En cours|Validee|Livree|Annulee)$")


# --- Assortiments (Neo4j ASSORTI_A) ---
class AssortimentInput(BaseModel):
    produit_a: str
    produit_b: str
    score: float = Field(default=0.85, ge=0.0, le=1.0)
    raison: str = "Assorti par l'administrateur"


# --- Complete My Look ---
class CompleteLookRequest(BaseModel):
    occasion: str = "Mariage"
    couleur: str = "Vert emeraude"
    style: str = "Traditionnel"
    budget_max: float = Field(default=500, gt=0)