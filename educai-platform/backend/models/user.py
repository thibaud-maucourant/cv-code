from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime
from .domain import Domain, UserType, SpecialNeed, DifficultyLevel

class UserBase(BaseModel):
    """Modèle de base pour un utilisateur"""
    username: str = Field(..., min_length=3, max_length=50, description="Nom d'utilisateur")
    email: EmailStr = Field(..., description="Adresse email")
    full_name: str = Field(..., description="Nom complet")
    user_type: UserType = Field(default=UserType.STUDENT, description="Type d'utilisateur")
    
class UserProfile(BaseModel):
    """Profil utilisateur pour la personnalisation"""
    # Domaines d'intérêt
    favorite_domains: List[Domain] = Field(
        default=[Domain.MATHS, Domain.FRENCH],
        description="Domaines préférés"
    )
    
    # Centres d'intérêt (thèmes pour personnaliser les exercices)
    interests: List[str] = Field(
        default=[],
        description="Centres d'intérêt (ex: foot, pizza, musique)"
    )
    
    # Niveau par défaut
    default_difficulty: DifficultyLevel = Field(
        default=DifficultyLevel.MEDIUM,
        description="Niveau de difficulté par défaut"
    )
    
    # Besoins spécifiques
    special_needs: List[SpecialNeed] = Field(
        default=[SpecialNeed.NONE],
        description="Besoins spécifiques"
    )
    
    # Objectif (ex: "Devenir développeur", "Passer le brevet")
    goal: Optional[str] = Field(
        default=None,
        description="Objectif principal"
    )
    
    # Préférences d'apprentissage
    prefers_audio: bool = Field(
        default=False,
        description="Préfère le mode audio"
    )
    prefers_visual: bool = Field(
        default=True,
        description="Préfère les supports visuels"
    )

class UserCreate(UserBase):
    """Modèle pour la création d'un utilisateur"""
    password: str = Field(..., min_length=8, description="Mot de passe")
    profile: UserProfile = Field(default_factory=UserProfile)

class UserUpdate(BaseModel):
    """Modèle pour la mise à jour d'un utilisateur"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    user_type: Optional[UserType] = None
    profile: Optional[UserProfile] = None

class User(UserBase):
    """Modèle complet d'un utilisateur"""
    id: int
    hashed_password: str
    profile: UserProfile
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    
    class Config:
        from_attributes = True
