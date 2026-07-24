# Models for EducAI Platform
from .user import User, UserCreate, UserUpdate
from .exercise import Exercise, ExerciseCreate, ExerciseResponse
from .lesson import Lesson, LessonCreate
from .domain import Domain

__all__ = [
    "User", "UserCreate", "UserUpdate",
    "Exercise", "ExerciseCreate", "ExerciseResponse",
    "Lesson", "LessonCreate",
    "Domain"
]
