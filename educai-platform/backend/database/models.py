"""
Modèles SQLAlchemy pour la base de données
"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
from ..models.domain import Domain, DifficultyLevel, UserType, SpecialNeed
import enum


# Énumérations pour SQLAlchemy
class DomainEnum(enum.Enum):
    maths = "maths"
    francais = "francais"
    histoire = "histoire"
    sciences = "sciences"
    physique = "physique"
    chimie = "chimie"
    geographie = "geographie"
    anglais = "anglais"
    code = "code"
    maconnerie = "maconnerie"
    batiment = "batiment"
    cuisine = "cuisine"
    electricite = "electricite"
    plomberie = "plomberie"

class DifficultyEnum(enum.Enum):
    facile = "facile"
    moyen = "moyen"
    difficile = "difficile"
    expert = "expert"

class UserTypeEnum(enum.Enum):
    eleve = "eleve"
    professeur = "professeur"
    adulte = "adulte"

class SpecialNeedEnum(enum.Enum):
    TDAH = "TDAH"
    dyslexie = "dyslexie"
    dyscalculie = "dyscalculie"
    autisme = "autisme"
    deficience_visuelle = "deficience_visuelle"
    deficience_auditive = "deficience_auditive"
    aucun = "aucun"


# Modèle Utilisateur
class DBUser(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    user_type = Column(Enum(UserTypeEnum), default=UserTypeEnum.eleve, nullable=False)
    
    # Profil utilisateur (JSON pour flexibilité)
    profile = Column(JSON, default={})
    
    # Statut
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations
    exercises = relationship("DBExercise", back_populates="creator")
    lessons = relationship("DBLesson", back_populates="creator")
    responses = relationship("DBExerciseResponse", back_populates="user")
    progress = relationship("DBLessonProgress", back_populates="user")


# Modèle Exercice
class DBExercise(Base):
    __tablename__ = "exercises"
    
    id = Column(Integer, primary_key=True, index=True)
    domain = Column(Enum(DomainEnum), nullable=False)
    difficulty = Column(Enum(DifficultyEnum), nullable=False)
    question = Column(Text, nullable=False)
    theme = Column(String(50), nullable=True)
    hint = Column(Text, nullable=True)
    explanation = Column(Text, nullable=True)
    
    # Réponse attendue
    expected_answer = Column(Text, nullable=True)
    expected_answer_type = Column(String(20), nullable=True)  # text, number, code, multiple_choice
    
    # Pour les QCM
    options = Column(JSON, nullable=True)  # Liste d'options
    correct_option_index = Column(Integer, nullable=True)
    
    # Métadonnées
    tags = Column(JSON, default=[])  # Liste de tags
    
    # Statistiques
    success_rate = Column(Float, default=0.0)
    attempt_count = Column(Integer, default=0)
    
    # Génération par IA
    is_ai_generated = Column(Boolean, default=False)
    ai_prompt = Column(Text, nullable=True)
    
    # Relations
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    creator = relationship("DBUser", back_populates="exercises")
    responses = relationship("DBExerciseResponse", back_populates="exercise")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# Modèle Réponse à un exercice
class DBExerciseResponse(Base):
    __tablename__ = "exercise_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    exercise_id = Column(Integer, ForeignKey("exercises.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    answer = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=True)
    feedback = Column(Text, nullable=True)
    time_spent = Column(Float, nullable=True)  # en secondes
    
    # Relations
    exercise = relationship("DBExercise", back_populates="responses")
    user = relationship("DBUser", back_populates="responses")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Modèle Leçon
class DBLesson(Base):
    __tablename__ = "lessons"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    domain = Column(Enum(DomainEnum), nullable=False)
    difficulty = Column(Enum(DifficultyEnum), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=False)
    
    # Exercices associés (JSON pour flexibilité)
    exercise_ids = Column(JSON, default=[])
    
    # Prérequis
    prerequisites = Column(JSON, default=[])
    
    # Durée estimée (en minutes)
    estimated_duration = Column(Integer, nullable=True)
    
    # Tags
    tags = Column(JSON, default=[])
    
    # Statistiques
    view_count = Column(Integer, default=0)
    completion_rate = Column(Float, default=0.0)
    
    # Relations
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    creator = relationship("DBUser", back_populates="lessons")
    progress = relationship("DBLessonProgress", back_populates="lesson")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# Modèle Progression dans une leçon
class DBLessonProgress(Base):
    __tablename__ = "lesson_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    is_completed = Column(Boolean, default=False)
    progress_percentage = Column(Float, default=0.0)
    last_accessed = Column(DateTime(timezone=True), default=func.now())
    notes = Column(Text, nullable=True)
    
    # Relations
    user = relationship("DBUser", back_populates="progress")
    lesson = relationship("DBLesson", back_populates="progress")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Clé unique pour éviter les doublons
    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson"),
    )


# Modèle Projet Final (pour examens)
class DBFinalProject(Base):
    __tablename__ = "final_projects"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    domain = Column(Enum(DomainEnum), nullable=False)
    description = Column(Text, nullable=False)
    requirements = Column(JSON, default=[])  # Liste des exigences
    difficulty = Column(Enum(DifficultyEnum), nullable=False)
    estimated_duration = Column(Integer, nullable=True)  # en heures
    
    # Relations
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    creator = relationship("DBUser")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# Modèle Soumission de Projet Final
class DBProjectSubmission(Base):
    __tablename__ = "project_submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("final_projects.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    submission_data = Column(JSON, nullable=False)  # Contenu de la soumission
    status = Column(String(20), default="pending")  # pending, submitted, reviewed, approved, rejected
    grade = Column(Float, nullable=True)  # Note sur 20
    feedback = Column(Text, nullable=True)
    
    # Relations
    project = relationship("DBFinalProject")
    user = relationship("DBUser")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
