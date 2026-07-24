"""
Point d'entrée principal de l'API EducAI
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .database.database import create_tables, engine
from .database.models import Base
from .routes import users_router, exercises_router, lessons_router, domains_router
from .ai.exercise_generator import ExerciseGenerator
import logging

# Configurer le logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Créer l'application FastAPI
app = FastAPI(
    title="EducAI Platform API",
    description="""
    API pour la plateforme éducative EducAI.
    
    ## Fonctionnalités
    
    * **Utilisateurs** : Gestion des comptes élèves, professeurs et adultes
    * **Exercices** : Génération et gestion d'exercices personnalisés
    * **Leçons** : Création et suivi de leçons
    * **Domaines** : Liste des matières scolaires et métiers disponibles
    
    ## Authentification
    
    Utilisez `/api/users/token` pour obtenir un token JWT, puis incluez-le dans les headers :
    ```
    Authorization: Bearer <votre_token>
    ```
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configurer CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routeurs
app.include_router(users_router)
app.include_router(exercises_router)
app.include_router(lessons_router)
app.include_router(domains_router)


# Événement au démarrage de l'application
@app.on_event("startup")
async def startup_event():
    """
    Initialise la base de données et charge les données de base.
    """
    logger.info("Démarrage de l'API EducAI...")
    
    # Créer les tables si elles n'existent pas
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Tables de la base de données créées avec succès.")
    except Exception as e:
        logger.error(f"Erreur lors de la création des tables : {str(e)}")
        raise
    
    # Initialiser le générateur d'exercices
    logger.info("Générateur d'exercices initialisé.")
    
    logger.info("API EducAI prête à recevoir des requêtes.")


# Événement à l'arrêt de l'application
@app.on_event("shutdown")
async def shutdown_event():
    """
    Nettoyage à l'arrêt de l'application.
    """
    logger.info("Arrêt de l'API EducAI...")


# Route racine
@app.get("/", tags=["root"])
async def root():
    """
    Route racine de l'API.
    """
    return {
        "message": "Bienvenue sur l'API EducAI Platform !",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


# Route de test pour la génération d'exercices
@app.get("/test/generate-exercise", tags=["test"])
async def test_generate_exercise(
    domain: str = "maths",
    difficulty: str = "facile",
    theme: str = "foot"
):
    """
    Route de test pour générer un exercice.
    
    Args:
        domain: Domaine (maths, francais, etc.)
        difficulty: Niveau de difficulté (facile, moyen, difficile)
        theme: Thème (foot, pizza, etc.)
    
    Returns:
        dict: Exercice généré
    """
    try:
        from .models.domain import Domain, DifficultyLevel
        
        domain_enum = Domain(domain)
        difficulty_enum = DifficultyLevel(difficulty)
        
        exercise = ExerciseGenerator.generate_exercise(
            domain=domain_enum,
            difficulty=difficulty_enum,
            interests=[theme]
        )
        
        return {
            "domain": exercise.domain.value,
            "difficulty": exercise.difficulty.value,
            "question": exercise.question,
            "theme": exercise.theme,
            "hint": exercise.hint,
            "expected_answer": exercise.expected_answer
        }
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Erreur lors de la génération de l'exercice : {str(e)}"
        )


# Route de santé
@app.get("/health", tags=["health"])
async def health_check():
    """
    Vérifie que l'API fonctionne correctement.
    """
    return {
        "status": "healthy",
        "message": "L'API EducAI fonctionne correctement."
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "educai-platform.backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
