from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Configuration de la base de données
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./educai.db")

# Créer le moteur SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {},
    echo=False  # Mettre à True pour le débogage
)

# Créer la session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()

# Middleware pour obtenir la session de base de données
def get_db():
    """
    Génère une session de base de données.
    À utiliser avec FastAPI Dependency Injection.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Créer les tables si elles n'existent pas
def create_tables():
    """Crée toutes les tables dans la base de données"""
    Base.metadata.create_all(bind=engine)

# Fermer la connexion à la base de données
def close_db():
    """Fermer toutes les connexions à la base de données"""
    engine.dispose()
