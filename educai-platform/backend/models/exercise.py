from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from .domain import Domain, DifficultyLevel

class ExerciseBase(BaseModel):
    """Modèle de base pour un exercice"""
    domain: Domain = Field(..., description="Domaine de l'exercice")
    difficulty: DifficultyLevel = Field(..., description="Niveau de difficulté")
    question: str = Field(..., description="Question de l'exercice")
    theme: Optional[str] = Field(None, description="Thème personnalisé (ex: foot, pizza)")
    hint: Optional[str] = Field(None, description="Indice pour l'exercice")
    explanation: Optional[str] = Field(None, description="Explication détaillée")
    
class ExerciseCreate(ExerciseBase):
    """Modèle pour la création d'un exercice"""
    # Réponse attendue (pour correction automatique)
    expected_answer: Optional[str] = Field(None, description="Réponse attendue (texte)")
    expected_answer_type: Optional[str] = Field(
        None,
        description="Type de réponse (text, number, code, multiple_choice)"
    )
    
    # Pour les QCM
    options: Optional[List[str]] = Field(None, description="Options pour QCM")
    correct_option_index: Optional[int] = Field(None, description="Index de la bonne réponse pour QCM")
    
    # Métadonnées pour la génération
    tags: List[str] = Field(default_factory=list, description="Tags pour catégorisation")
    
class ExerciseResponse(BaseModel):
    """Réponse d'un utilisateur à un exercice"""
    exercise_id: int
    user_id: int
    answer: str = Field(..., description="Réponse de l'utilisateur")
    is_correct: Optional[bool] = None
    feedback: Optional[str] = None
    time_spent: Optional[float] = Field(None, description="Temps passé en secondes")
    
class Exercise(ExerciseBase):
    """Modèle complet d'un exercice"""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = Field(None, description="ID de l'utilisateur qui a créé l'exercice")
    
    # Statistiques
    success_rate: float = Field(default=0.0, description="Taux de réussite")
    attempt_count: int = Field(default=0, description="Nombre de tentatives")
    
    # Pour les exercices générés par IA
    is_ai_generated: bool = Field(default=False, description="Généré par IA")
    ai_prompt: Optional[str] = Field(None, description="Prompt utilisé pour la génération")
    
    class Config:
        from_attributes = True

class ExerciseFeedback(BaseModel):
    """Feedback après soumission d'une réponse"""
    is_correct: bool
    feedback: str
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    next_exercise_difficulty: Optional[DifficultyLevel] = None
    
    # Suggestions pour l'utilisateur
    suggestions: List[str] = Field(default_factory=list)
