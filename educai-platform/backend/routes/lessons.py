"""
Routes pour la gestion des leçons
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime
from ..models.lesson import Lesson, LessonCreate, LessonProgress
from ..models.domain import Domain, DifficultyLevel
from ..database.database import get_db
from ..database.models import DBLesson, DBLessonProgress
from ..models.user import User
from .users import get_current_user

router = APIRouter(prefix="/api/lessons", tags=["lessons"])


@router.post("/", response_model=Lesson, status_code=status.HTTP_201_CREATED)
async def create_lesson(
    lesson: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crée une nouvelle leçon.
    
    Args:
        lesson: Données de la leçon à créer
    
    Returns:
        Lesson: Leçon créée
    """
    try:
        # Créer la leçon dans la base de données
        db_lesson = DBLesson(
            title=lesson.title,
            domain=lesson.domain,
            difficulty=lesson.difficulty,
            content=lesson.content,
            summary=lesson.summary,
            exercise_ids=lesson.exercise_ids,
            prerequisites=lesson.prerequisites,
            estimated_duration=lesson.estimated_duration,
            tags=lesson.tags,
            created_by=current_user.id,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        db.add(db_lesson)
        db.commit()
        db.refresh(db_lesson)
        
        return Lesson(
            id=db_lesson.id,
            title=db_lesson.title,
            domain=db_lesson.domain,
            difficulty=db_lesson.difficulty,
            content=db_lesson.content,
            summary=db_lesson.summary,
            created_at=db_lesson.created_at,
            updated_at=db_lesson.updated_at,
            view_count=db_lesson.view_count,
            completion_rate=db_lesson.completion_rate
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la création de la leçon : {str(e)}"
        )


@router.get("/", response_model=List[Lesson])
async def get_lessons(
    domain: Optional[Domain] = None,
    difficulty: Optional[DifficultyLevel] = None,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Récupère une liste de leçons avec filtres optionnels.
    
    Args:
        domain: Filtre par domaine
        difficulty: Filtre par niveau de difficulté
        limit: Nombre maximum de leçons à retourner
        offset: Décalage pour la pagination
    
    Returns:
        List[Lesson]: Liste de leçons
    """
    try:
        query = db.query(DBLesson)
        
        if domain:
            query = query.filter(DBLesson.domain == domain)
        if difficulty:
            query = query.filter(DBLesson.difficulty == difficulty)
        
        lessons = query.offset(offset).limit(limit).all()
        
        return [
            Lesson(
                id=l.id,
                title=l.title,
                domain=l.domain,
                difficulty=l.difficulty,
                content=l.content,
                summary=l.summary,
                created_at=l.created_at,
                updated_at=l.updated_at,
                view_count=l.view_count,
                completion_rate=l.completion_rate
            )
            for l in lessons
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des leçons : {str(e)}"
        )


@router.get("/{lesson_id}", response_model=Lesson)
async def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    """
    Récupère une leçon spécifique par son ID.
    
    Args:
        lesson_id: ID de la leçon
    
    Returns:
        Lesson: Leçon demandée
    """
    try:
        db_lesson = db.query(DBLesson).filter(DBLesson.id == lesson_id).first()
        if not db_lesson:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Leçon non trouvée"
            )
        
        # Incrémenter le compteur de vues
        db_lesson.view_count += 1
        db.commit()
        db.refresh(db_lesson)
        
        return Lesson(
            id=db_lesson.id,
            title=db_lesson.title,
            domain=db_lesson.domain,
            difficulty=db_lesson.difficulty,
            content=db_lesson.content,
            summary=db_lesson.summary,
            created_at=db_lesson.created_at,
            updated_at=db_lesson.updated_at,
            view_count=db_lesson.view_count,
            completion_rate=db_lesson.completion_rate
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération de la leçon : {str(e)}"
        )


@router.put("/{lesson_id}", response_model=Lesson)
async def update_lesson(
    lesson_id: int,
    lesson_update: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Met à jour une leçon.
    
    Args:
        lesson_id: ID de la leçon à mettre à jour
        lesson_update: Données de mise à jour
    
    Returns:
        Lesson: Leçon mise à jour
    """
    try:
        db_lesson = db.query(DBLesson).filter(DBLesson.id == lesson_id).first()
        if not db_lesson:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Leçon non trouvée"
            )
        
        # Vérifier que l'utilisateur est le créateur ou un professeur
        if current_user.user_type != "professeur" and db_lesson.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas la permission de modifier cette leçon"
            )
        
        # Mettre à jour les champs
        if lesson_update.title:
            db_lesson.title = lesson_update.title
        if lesson_update.domain:
            db_lesson.domain = lesson_update.domain
        if lesson_update.difficulty:
            db_lesson.difficulty = lesson_update.difficulty
        if lesson_update.content:
            db_lesson.content = lesson_update.content
        if lesson_update.summary:
            db_lesson.summary = lesson_update.summary
        if lesson_update.exercise_ids:
            db_lesson.exercise_ids = lesson_update.exercise_ids
        if lesson_update.prerequisites:
            db_lesson.prerequisites = lesson_update.prerequisites
        if lesson_update.estimated_duration:
            db_lesson.estimated_duration = lesson_update.estimated_duration
        if lesson_update.tags:
            db_lesson.tags = lesson_update.tags
        
        db_lesson.updated_at = datetime.now()
        
        db.commit()
        db.refresh(db_lesson)
        
        return Lesson(
            id=db_lesson.id,
            title=db_lesson.title,
            domain=db_lesson.domain,
            difficulty=db_lesson.difficulty,
            content=db_lesson.content,
            summary=db_lesson.summary,
            created_at=db_lesson.created_at,
            updated_at=db_lesson.updated_at,
            view_count=db_lesson.view_count,
            completion_rate=db_lesson.completion_rate
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour de la leçon : {str(e)}"
        )


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Supprime une leçon.
    
    Args:
        lesson_id: ID de la leçon à supprimer
    """
    try:
        db_lesson = db.query(DBLesson).filter(DBLesson.id == lesson_id).first()
        if not db_lesson:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Leçon non trouvée"
            )
        
        # Vérifier que l'utilisateur est le créateur ou un professeur
        if current_user.user_type != "professeur" and db_lesson.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas la permission de supprimer cette leçon"
            )
        
        db.delete(db_lesson)
        db.commit()
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la suppression de la leçon : {str(e)}"
        )


@router.post("/{lesson_id}/progress", response_model=LessonProgress)
async def update_lesson_progress(
    lesson_id: int,
    progress_percentage: float,
    is_completed: bool = False,
    notes: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Met à jour la progression d'un utilisateur dans une leçon.
    
    Args:
        lesson_id: ID de la leçon
        progress_percentage: Pourcentage de progression (0-100)
        is_completed: Si la leçon est terminée
        notes: Notes personnelles
    
    Returns:
        LessonProgress: Progression mise à jour
    """
    try:
        # Vérifier que la leçon existe
        db_lesson = db.query(DBLesson).filter(DBLesson.id == lesson_id).first()
        if not db_lesson:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Leçon non trouvée"
            )
        
        # Vérifier ou créer la progression
        db_progress = db.query(DBLessonProgress).filter(
            DBLessonProgress.user_id == current_user.id,
            DBLessonProgress.lesson_id == lesson_id
        ).first()
        
        if db_progress:
            # Mettre à jour la progression existante
            db_progress.progress_percentage = progress_percentage
            db_progress.is_completed = is_completed
            if notes:
                db_progress.notes = notes
            db_progress.last_accessed = datetime.now()
            db_progress.updated_at = datetime.now()
        else:
            # Créer une nouvelle progression
            db_progress = DBLessonProgress(
                user_id=current_user.id,
                lesson_id=lesson_id,
                progress_percentage=progress_percentage,
                is_completed=is_completed,
                notes=notes,
                last_accessed=datetime.now(),
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.add(db_progress)
        
        db.commit()
        db.refresh(db_progress)
        
        # Mettre à jour le taux de complétion de la leçon
        total_users = db.query(DBLessonProgress).filter(
            DBLessonProgress.lesson_id == lesson_id
        ).count()
        completed_users = db.query(DBLessonProgress).filter(
            DBLessonProgress.lesson_id == lesson_id,
            DBLessonProgress.is_completed == True
        ).count()
        
        if total_users > 0:
            db_lesson.completion_rate = (completed_users / total_users) * 100
            db.commit()
        
        return LessonProgress(
            user_id=db_progress.user_id,
            lesson_id=db_progress.lesson_id,
            is_completed=db_progress.is_completed,
            progress_percentage=db_progress.progress_percentage,
            last_accessed=db_progress.last_accessed,
            notes=db_progress.notes
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour de la progression : {str(e)}"
        )


@router.get("/user/{user_id}/progress", response_model=List[LessonProgress])
async def get_user_lesson_progress(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupère la progression d'un utilisateur dans toutes les leçons.
    
    Args:
        user_id: ID de l'utilisateur
    
    Returns:
        List[LessonProgress]: Liste des progressions
    """
    try:
        # Vérifier que l'utilisateur actuel est un professeur ou l'utilisateur lui-même
        if current_user.user_type != "professeur" and current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas la permission d'accéder à cette ressource"
            )
        
        progress_list = db.query(DBLessonProgress).filter(
            DBLessonProgress.user_id == user_id
        ).all()
        
        return [
            LessonProgress(
                user_id=p.user_id,
                lesson_id=p.lesson_id,
                is_completed=p.is_completed,
                progress_percentage=p.progress_percentage,
                last_accessed=p.last_accessed,
                notes=p.notes
            )
            for p in progress_list
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération de la progression : {str(e)}"
        )
