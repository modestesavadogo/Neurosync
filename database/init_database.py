# init_database.py
from database.database import init_db, Base, engine
from models.user import User
from models.profile import Profile
from models.scenario import Scenario, ScenarioResult
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    print("🗄️  Création des tables de la base de données...")
    
    try:
        # Créer toutes les tables
        Base.metadata.create_all(bind=engine)
        print("✅ Tables créées avec succès!")
        print("Tables disponibles :")
        for table in Base.metadata.tables.keys():
            print(f"  - {table}")
            
    except Exception as e:
        print(f"❌ Erreur : {e}")