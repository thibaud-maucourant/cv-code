"""
Routes pour la gestion des utilisateurs
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import List, Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from ..models.user import User, UserCreate, UserUpdate, UserProfile
from ..models.domain import Domain, UserType, SpecialNeed, DifficultyLevel
from ..database.database import get_db
from ..database.models import DBUser
from pydantic import EmailStr

router = APIRouter(prefix="/api/users", tags=["users"])

# Configuration de la sécurité
SECRET_KEY = "votre_cle_secrete_a_changer_en_production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Contexte pour le hachage des mots de passe
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Schéma OAuth2 pour l'authentification
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/users/token")


# Fonctions utilitaires
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie un mot de passe."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash un mot de passe."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Crée un token JWT."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Récupère l'utilisateur actuel à partir du token JWT.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Impossible de valider les identifiants",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(DBUser).filter(DBUser.username == username).first()
    if user is None:
        raise credentials_exception
    
    return User(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        user_type=user.user_type,
        hashed_password=user.hashed_password,
        profile=user.profile,
        created_at=user.created_at,
        updated_at=user.updated_at,
        is_active=user.is_active
    )


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Inscrit un nouvel utilisateur.
    
    Args:
        user: Données de l'utilisateur à créer
    
    Returns:
        User: Utilisateur créé
    """
    try:
        # Vérifier si l'utilisateur existe déjà
        db_user = db.query(DBUser).filter(
            (DBUser.username == user.username) | (DBUser.email == user.email)
        ).first()
        
        if db_user:
            if db_user.username == user.username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ce nom d'utilisateur est déjà pris"
                )
            if db_user.email == user.email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cette adresse email est déjà utilisée"
                )
        
        # Hasher le mot de passe
        hashed_password = get_password_hash(user.password)
        
        # Créer l'utilisateur dans la base de données
        db_user = DBUser(
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            hashed_password=hashed_password,
            user_type=user.user_type,
            profile=user.profile.model_dump() if hasattr(user.profile, 'model_dump') else user.profile.dict(),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_active=True
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        # Retourner l'utilisateur créé (sans le mot de passe)
        return User(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            full_name=db_user.full_name,
            user_type=db_user.user_type,
            hashed_password=db_user.hashed_password,
            profile=db_user.profile,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
            is_active=db_user.is_active
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'inscription : {str(e)}"
        )


@router.post("/token")
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Authentifie un utilisateur et retourne un token JWT.
    
    Args:
        form_data: Formulaire de connexion (username, password)
    
    Returns:
        dict: Token JWT
    """
    user = db.query(DBUser).filter(DBUser.username == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nom d'utilisateur ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id, "user_type": user.user_type.value},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "user_type": user.user_type.value
    }


@router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Récupère les informations de l'utilisateur actuel.
    
    Returns:
        User: Utilisateur actuel
    """
    return current_user


@router.get("/", response_model=List[User])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupère une liste d'utilisateurs (réservé aux professeurs/admin).
    
    Args:
        skip: Nombre d'utilisateurs à ignorer
        limit: Nombre maximum d'utilisateurs à retourner
    
    Returns:
        List[User]: Liste d'utilisateurs
    """
    try:
        # Vérifier que l'utilisateur actuel est un professeur
        if current_user.user_type != UserType.TEACHER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Seuls les professeurs peuvent accéder à cette ressource"
            )
        
        users = db.query(DBUser).offset(skip).limit(limit).all()
        
        return [
            User(
                id=u.id,
                username=u.username,
                email=u.email,
                full_name=u.full_name,
                user_type=u.user_type,
                hashed_password=u.hashed_password,
                profile=u.profile,
                created_at=u.created_at,
                updated_at=u.updated_at,
                is_active=u.is_active
            )
            for u in users
        ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des utilisateurs : {str(e)}"
        )


@router.get("/{user_id}", response_model=User)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupère un utilisateur spécifique par son ID.
    
    Args:
        user_id: ID de l'utilisateur
    
    Returns:
        User: Utilisateur demandé
    """
    try:
        # Vérifier que l'utilisateur actuel est un professeur ou l'utilisateur lui-même
        if current_user.user_type != UserType.TEACHER and current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas la permission d'accéder à cette ressource"
            )
        
        db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )
        
        return User(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            full_name=db_user.full_name,
            user_type=db_user.user_type,
            hashed_password=db_user.hashed_password,
            profile=db_user.profile,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
            is_active=db_user.is_active
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération de l'utilisateur : {str(e)}"
        )


@router.put("/{user_id}", response_model=User)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Met à jour un utilisateur.
    
    Args:
        user_id: ID de l'utilisateur à mettre à jour
        user_update: Données de mise à jour
    
    Returns:
        User: Utilisateur mis à jour
    """
    try:
        # Vérifier que l'utilisateur actuel est un professeur ou l'utilisateur lui-même
        if current_user.user_type != UserType.TEACHER and current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas la permission de modifier cet utilisateur"
            )
        
        db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )
        
        # Mettre à jour les champs
        if user_update.username:
            db_user.username = user_update.username
        if user_update.email:
            db_user.email = user_update.email
        if user_update.full_name:
            db_user.full_name = user_update.full_name
        if user_update.user_type:
            db_user.user_type = user_update.user_type
        if user_update.profile:
            db_user.profile = user_update.profile.model_dump() if hasattr(user_update.profile, 'model_dump') else user_update.profile.dict()
        
        db_user.updated_at = datetime.now()
        
        db.commit()
        db.refresh(db_user)
        
        return User(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            full_name=db_user.full_name,
            user_type=db_user.user_type,
            hashed_password=db_user.hashed_password,
            profile=db_user.profile,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
            is_active=db_user.is_active
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour de l'utilisateur : {str(e)}"
        )


@router.put("/{user_id}/profile", response_model=User)
async def update_user_profile(
    user_id: int,
    profile: UserProfile,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Met à jour le profil d'un utilisateur.
    
    Args:
        user_id: ID de l'utilisateur
        profile: Nouveau profil
    
    Returns:
        User: Utilisateur avec le profil mis à jour
    """
    try:
        # Vérifier que l'utilisateur actuel est l'utilisateur lui-même
        if current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous ne pouvez modifier que votre propre profil"
            )
        
        db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )
        
        # Mettre à jour le profil
        db_user.profile = profile.model_dump() if hasattr(profile, 'model_dump') else profile.dict()
        db_user.updated_at = datetime.now()
        
        db.commit()
        db.refresh(db_user)
        
        return User(
            id=db_user.id,
            username=db_user.username,
            email=db_user.email,
            full_name=db_user.full_name,
            user_type=db_user.user_type,
            hashed_password=db_user.hashed_password,
            profile=db_user.profile,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
            is_active=db_user.is_active
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la mise à jour du profil : {str(e)}"
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Supprime un utilisateur.
    
    Args:
        user_id: ID de l'utilisateur à supprimer
    """
    try:
        # Vérifier que l'utilisateur actuel est un professeur ou l'utilisateur lui-même
        if current_user.user_type != UserType.TEACHER and current_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas la permission de supprimer cet utilisateur"
            )
        
        db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )
        
        db.delete(db_user)
        db.commit()
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la suppression de l'utilisateur : {str(e)}"
        )
