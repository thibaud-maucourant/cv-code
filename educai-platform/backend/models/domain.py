from enum import Enum
from pydantic import BaseModel

class SchoolSubject(str, Enum):
    """Matières scolaires"""
    MATHS = "maths"
    FRENCH = "francais"
    HISTORY = "histoire"
    SCIENCE = "sciences"
    PHYSICS = "physique"
    CHEMISTRY = "chimie"
    GEOGRAPHY = "geographie"
    ENGLISH = "anglais"

class TradeDomain(str, Enum):
    """Domaines métiers"""
    CODE = "code"
    MASONRY = "maconnerie"
    BUILDING = "batiment"
    COOKING = "cuisine"
    ELECTRICITY = "electricite"
    PLUMBING = "plomberie"

class Domain(str, Enum):
    """Tous les domaines (scolaire + métiers)"""
    # Scolaire
    MATHS = "maths"
    FRENCH = "francais"
    HISTORY = "histoire"
    SCIENCE = "sciences"
    PHYSICS = "physique"
    CHEMISTRY = "chimie"
    GEOGRAPHY = "geographie"
    ENGLISH = "anglais"
    
    # Métiers
    CODE = "code"
    MASONRY = "maconnerie"
    BUILDING = "batiment"
    COOKING = "cuisine"
    ELECTRICITY = "electricite"
    PLUMBING = "plomberie"

class DifficultyLevel(str, Enum):
    """Niveaux de difficulté"""
    EASY = "facile"
    MEDIUM = "moyen"
    HARD = "difficile"
    EXPERT = "expert"

class UserType(str, Enum):
    """Type d'utilisateur"""
    STUDENT = "eleve"
    TEACHER = "professeur"
    ADULT = "adulte"

class SpecialNeed(str, Enum):
    """Besoins spécifiques"""
    ADHD = "TDAH"
    DYSLEXIA = "dyslexie"
    DYSCALCULIA = "dyscalculie"
    AUTISM = "autisme"
    VISUAL_IMPAIRMENT = "deficience_visuelle"
    HEARING_IMPAIRMENT = "deficience_auditive"
    NONE = "aucun"

class DomainModel(BaseModel):
    """Modèle pour les domaines"""
    name: Domain
    display_name: str
    category: str  # "scolaire" ou "metier"
    
    @classmethod
    def get_all(cls) -> list:
        """Retourne tous les domaines disponibles"""
        return [
            {"name": Domain.MATHS, "display_name": "Mathématiques", "category": "scolaire"},
            {"name": Domain.FRENCH, "display_name": "Français", "category": "scolaire"},
            {"name": Domain.HISTORY, "display_name": "Histoire", "category": "scolaire"},
            {"name": Domain.SCIENCE, "display_name": "Sciences", "category": "scolaire"},
            {"name": Domain.PHYSICS, "display_name": "Physique", "category": "scolaire"},
            {"name": Domain.CHEMISTRY, "display_name": "Chimie", "category": "scolaire"},
            {"name": Domain.GEOGRAPHY, "display_name": "Géographie", "category": "scolaire"},
            {"name": Domain.ENGLISH, "display_name": "Anglais", "category": "scolaire"},
            {"name": Domain.CODE, "display_name": "Code/Développement", "category": "metier"},
            {"name": Domain.MASONRY, "display_name": "Maçonnerie", "category": "metier"},
            {"name": Domain.BUILDING, "display_name": "Bâtiment", "category": "metier"},
            {"name": Domain.COOKING, "display_name": "Cuisine", "category": "metier"},
            {"name": Domain.ELECTRICITY, "display_name": "Électricité", "category": "metier"},
            {"name": Domain.PLUMBING, "display_name": "Plomberie", "category": "metier"},
        ]
