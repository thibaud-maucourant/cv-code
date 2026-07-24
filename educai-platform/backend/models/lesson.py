from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from .domain import Domain, DifficultyLevel

class LessonBase(BaseModel):
    """Modèle de base pour une leçon"""
    title: str = Field(..., description="Titre de la leçon")
    domain: Domain = Field(..., description="Domaine de la leçon")
    difficulty: DifficultyLevel = Field(..., description="Niveau de difficulté")
    content: str = Field(..., description="Contenu de la leçon (Markdown/HTML)")
    summary: str = Field(..., description="Résumé de la leçon")
    
class LessonCreate(LessonBase):
    """Modèle pour la création d'une leçon"""
    # Exercices associés
    exercise_ids: List[int] = Field(default_factory=list, description="IDs des exercices associés")
    
    # Prérequis
    prerequisites: List[int] = Field(
        default_factory=list,
        description="IDs des leçons prérequises"
    )
    
    # Durée estimée (en minutes)
    estimated_duration: Optional[int] = Field(None, description="Durée estimée en minutes")
    
    # Tags
    tags: List[str] = Field(default_factory=list, description="Tags pour catégorisation")

class Lesson(LessonBase):
    """Modèle complet d'une leçon"""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = Field(None, description="ID de l'utilisateur qui a créé la leçon")
    
    # Statistiques
    view_count: int = Field(default=0, description="Nombre de vues")
    completion_rate: float = Field(default=0.0, description="Taux de complétion")
    
    class Config:
        from_attributes = True

class LessonProgress(BaseModel):
    """Progression d'un utilisateur dans une leçon"""
    user_id: int
    lesson_id: int
    is_completed: bool = Field(default=False, description="Leçon terminée")
    progress_percentage: float = Field(default=0.0, description="Pourcentage de progression")
    last_accessed: datetime = Field(default_factory=datetime.now, description="Dernier accès")
    notes: Optional[str] = Field(None, description="Notes personnelles")
