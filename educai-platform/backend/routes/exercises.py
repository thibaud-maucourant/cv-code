"""
Routes pour la gestion des exercices
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.exercise import Exercise, ExerciseCreate, ExerciseResponse, ExerciseFeedback
from ..models.domain import Domain, DifficultyLevel
from ..database.database import get_db
from ..database.models import DBExercise, DBExerciseResponse
from ..ai.exercise_generator import ExerciseGenerator
from ..ai.response_evaluator import ResponseEvaluator
from ..ai.difficulty_adapter import DifficultyAdapter
from datetime import datetime

router = APIRouter(prefix="/api/exercises", tags=["exercises"])

# Initialiser l'adaptateur de difficulté (en mémoire pour le MVP)
difficulty_adapter = DifficultyAdapter()


@router.post("/generate", response_model=ExerciseCreate)
async def generate_exercise(
    domain: Domain,
    difficulty: DifficultyLevel,
    interests: Optional[List[str]] = None,
    special_needs: Optional[List[str]] = None,
    user_id: Optional[int] = None
):
    """
    Génère un exercice personnalisé en fonction du profil utilisateur.
    
    Args:
        domain: Domaine de l'exercice (maths, francais, code, etc.)
        difficulty: Niveau de difficulté (facile, moyen, difficile, expert)
        interests: Centres d'intérêt de l'utilisateur (ex: ["foot", "pizza"])
        special_needs: Besoins spécifiques (ex: ["TDAH", "dyslexie"])
        user_id: ID de l'utilisateur (pour l'adaptation future)
    
    Returns:
        ExerciseCreate: Exercice généré
    """
    try:
        # Convertir les besoins spécifiques en enum
        special_needs_enum = []
        if special_needs:
            from ..models.domain import SpecialNeed
            for need in special_needs:
                try:
                    special_needs_enum.append(SpecialNeed(need))
                except ValueError:
                    continue
        
        # Générer l'exercice
        exercise = ExerciseGenerator.generate_exercise(
            domain=domain,
            difficulty=difficulty,
            interests=interests,
            special_needs=special_needs_enum if special_needs_enum else None
        )
        
        return exercise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération de l'exercice : {str(e)}"
        )


@router.post("/generate-multiple", response_model=List[ExerciseCreate])
async def generate_multiple_exercises(
    domain: Domain,
    difficulty: DifficultyLevel,
    count: int = 5,
    interests: Optional[List[str]] = None,
    special_needs: Optional[List[str]] = None
):
    """
    Génère plusieurs exercices personnalisés.
    
    Args:
        domain: Domaine des exercices
        difficulty: Niveau de difficulté
        count: Nombre d'exercices à générer (par défaut: 5)
        interests: Centres d'intérêt
        special_needs: Besoins spécifiques
    
    Returns:
        List[ExerciseCreate]: Liste d'exercices générés
    """
    try:
        # Convertir les besoins spécifiques en enum
        special_needs_enum = []
        if special_needs:
            from ..models.domain import SpecialNeed
            for need in special_needs:
                try:
                    special_needs_enum.append(SpecialNeed(need))
                except ValueError:
                    continue
        
        exercises = ExerciseGenerator.generate_multiple_exercises(
            domain=domain,
            difficulty=difficulty,
            count=count,
            interests=interests,
            special_needs=special_needs_enum if special_needs_enum else None
        )
        
        return exercises
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la génération des exercices : {str(e)}"
        )


@router.post("/evaluate", response_model=ExerciseFeedback)
async def evaluate_exercise_response(
    exercise: ExerciseCreate,
    user_answer: str,
    domain: Optional[Domain] = None,
    difficulty: Optional[DifficultyLevel] = None
):
    """
    Évalue une réponse d'utilisateur à un exercice.
    
    Args:
        exercise: Exercice concerné
        user_answer: Réponse de l'utilisateur
        domain: Domaine de l'exercice (optionnel)
        difficulty: Niveau de difficulté (optionnel)
    
    Returns:
        ExerciseFeedback: Feedback détaillé avec correction
    """
    try:
        feedback = ResponseEvaluator.evaluate_response(
            exercise=exercise,
            user_answer=user_answer,
            domain=domain or exercise.domain,
            difficulty=difficulty or exercise.difficulty
        )
        return feedback
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'évaluation : {str(e)}"
        )


@router.post("/", response_model=Exercise, status_code=status.HTTP_201_CREATED)
async def create_exercise(
    exercise: ExerciseCreate,
    db: Session = Depends(get_db)
):
    """
    Crée un nouvel exercice dans la base de données.
    
    Args:
        exercise: Données de l'exercice à créer
    
    Returns:
        Exercise: Exercice créé
    """
    try:
        # Créer l'exercice dans la base de données
        db_exercise = DBExercise(
            domain=exercise.domain,
            difficulty=exercise.difficulty,
            question=exercise.question,
            theme=exercise.theme,
            hint=exercise.hint,
            explanation=exercise.explanation,
            expected_answer=exercise.expected_answer,
            expected_answer_type=exercise.expected_answer_type,
            options=exercise.options,
            correct_option_index=exercise.correct_option_index,
            tags=exercise.tags,
            is_ai_generated=exercise.is_ai_generated,
            ai_prompt=exercise.ai_prompt,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        db.add(db_exercise)
        db.commit()
        db.refresh(db_exercise)
        
        # Retourner l'exercice créé
        return Exercise(
            id=db_exercise.id,
            domain=db_exercise.domain,
            difficulty=db_exercise.difficulty,
            question=db_exercise.question,
            theme=db_exercise.theme,
            hint=db_exercise.hint,
            explanation=db_exercise.explanation,
            created_at=db_exercise.created_at,
            updated_at=db_exercise.updated_at,
            success_rate=db_exercise.success_rate,
            attempt_count=db_exercise.attempt_count,
            is_ai_generated=db_exercise.is_ai_generated,
            ai_prompt=db_exercise.ai_prompt
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la création de l'exercice : {str(e)}"
        )


@router.get("/", response_model=List[Exercise])
async def get_exercises(
    domain: Optional[Domain] = None,
    difficulty: Optional[DifficultyLevel] = None,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Récupère une liste d'exercices avec filtres optionnels.
    
    Args:
        domain: Filtre par domaine
        difficulty: Filtre par niveau de difficulté
        limit: Nombre maximum d'exercices à retourner
        offset: Décalage pour la pagination
    
    Returns:
        List[Exercise]: Liste d'exercices
    """
    try:
        query = db.query(DBExercise)
        
        if domain:
            query = query.filter(DBExercise.domain == domain)
        if difficulty:
            query = query.filter(DBExercise.difficulty == difficulty)
        
        exercises = query.offset(offset).limit(limit).all()
        
        return [
            Exercise(
                id=e.id,
                domain=e.domain,
                difficulty=e.difficulty,
                question=e.question,
                theme=e.theme,
                hint=e.hint,
                explanation=e.explanation,
                created_at=e.created_at,
                updated_at=e.updated_at,
                success_rate=e.success_rate,
                attempt_count=e.attempt_count,
                is_ai_generated=e.is_ai_generated,
                ai_prompt=e.ai_prompt
            )
            for e in exercises
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des exercices : {str(e)}"
        )


@router.get("/{exercise_id}", response_model=Exercise)
async def get_exercise(exercise_id: int, db: Session = Depends(get_db)):
    """
    Récupère un exercice spécifique par son ID.
    
    Args:
        exercise_id: ID de l'exercice
    
    Returns:
        Exercise: Exercice demandé
    """
    try:
        db_exercise = db.query(DBExercise).filter(DBExercise.id == exercise_id).first()
        if not db_exercise:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exercice non trouvé"
            )
        
        return Exercise(
            id=db_exercise.id,
            domain=db_exercise.domain,
            difficulty=db_exercise.difficulty,
            question=db_exercise.question,
            theme=db_exercise.theme,
            hint=db_exercise.hint,
            explanation=db_exercise.explanation,
            created_at=db_exercise.created_at,
            updated_at=db_exercise.updated_at,
            success_rate=db_exercise.success_rate,
            attempt_count=db_exercise.attempt_count,
            is_ai_generated=db_exercise.is_ai_generated,
            ai_prompt=db_exercise.ai_prompt
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération de l'exercice : {str(e)}"
        )


@router.post("/{exercise_id}/respond", response_model=ExerciseFeedback)
async def submit_exercise_response(
    exercise_id: int,
    user_id: int,
    answer: str,
    time_spent: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Soumet une réponse à un exercice et reçoit un feedback.
    
    Args:
        exercise_id: ID de l'exercice
        user_id: ID de l'utilisateur
        answer: Réponse de l'utilisateur
        time_spent: Temps passé en secondes (optionnel)
    
    Returns:
        ExerciseFeedback: Feedback détaillé
    """
    try:
        # Récupérer l'exercice
        db_exercise = db.query(DBExercise).filter(DBExercise.id == exercise_id).first()
        if not db_exercise:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exercice non trouvé"
            )
        
        # Créer l'objet ExerciseCreate pour l'évaluation
        exercise_create = ExerciseCreate(
            domain=db_exercise.domain,
            difficulty=db_exercise.difficulty,
            question=db_exercise.question,
            expected_answer=db_exercise.expected_answer,
            expected_answer_type=db_exercise.expected_answer_type,
            options=db_exercise.options,
            correct_option_index=db_exercise.correct_option_index
        )
        
        # Évaluer la réponse
        feedback = ResponseEvaluator.evaluate_response(
            exercise=exercise_create,
            user_answer=answer,
            domain=db_exercise.domain,
            difficulty=db_exercise.difficulty
        )
        
        # Enregistrer la réponse dans la base de données
        db_response = DBExerciseResponse(
            exercise_id=exercise_id,
            user_id=user_id,
            answer=answer,
            is_correct=feedback.is_correct,
            feedback=feedback.feedback,
            time_spent=time_spent,
            created_at=datetime.now()
        )
        
        db.add(db_response)
        
        # Mettre à jour les statistiques de l'exercice
        db_exercise.attempt_count += 1
        if feedback.is_correct:
            db_exercise.success_rate = (
                (db_exercise.success_rate * (db_exercise.attempt_count - 1) + 1) / db_exercise.attempt_count
            )
        else:
            db_exercise.success_rate = (
                (db_exercise.success_rate * (db_exercise.attempt_count - 1)) / db_exercise.attempt_count
            )
        
        db.commit()
        db.refresh(db_exercise)
        
        # Enregistrer la réponse pour l'adaptation de difficulté
        difficulty_adapter.record_response(db_response, feedback.is_correct)
        
        return feedback
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la soumission de la réponse : {str(e)}"
        )


@router.get("/user/{user_id}/recommendations", response_model=List[ExerciseCreate])
async def get_recommended_exercises(
    user_id: int,
    domain: Optional[Domain] = None,
    count: int = 5
):
    """
    Récupère des exercices recommandés pour un utilisateur.
    
    Args:
        user_id: ID de l'utilisateur
        domain: Domaine spécifique (optionnel)
        count: Nombre d'exercices à recommander
    
    Returns:
        List[ExerciseCreate]: Liste d'exercices recommandés
    """
    try:
        # Pour le MVP, on génère simplement des exercices aléatoires
        # Dans une version future, on utilisera l'historique de l'utilisateur
        if domain:
            difficulty = DifficultyLevel.MEDIUM  # Par défaut
        else:
            domain = Domain.MATHS  # Domaine par défaut
            difficulty = DifficultyLevel.MEDIUM
        
        exercises = ExerciseGenerator.generate_multiple_exercises(
            domain=domain,
            difficulty=difficulty,
            count=count
        )
        
        return exercises
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la recommandation des exercices : {str(e)}"
        )
