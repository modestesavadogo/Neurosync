# database.py - Vérifiez ces lignes
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# IMPORTEZ TOUS LES MODÈLES ICI
from models.user import User
from models.profile import Profile
from models.scenario import Scenario, ScenarioResult

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///nurosync.db')
engine = create_engine(DATABASE_URL, echo=False)  # Mettez echo=True pour voir les requêtes SQL
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
from database.database_base import Base

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialise la base de données - IMPORTANT: Doit être appelé APRÈS la définition des modèles"""
    print("🔧 Initialisation de la base de données...")
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données initialisée avec succès!")