# Routes for EducAI Platform
from .users import router as users_router
from .exercises import router as exercises_router
from .lessons import router as lessons_router
from .domains import router as domains_router

__all__ = [
    "users_router",
    "exercises_router",
    "lessons_router",
    "domains_router"
]
