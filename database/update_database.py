# update_database.py
from database.database_base import Base
from models.user import User
from models.profile import Profile
from models.scenario import Scenario, ScenarioResult
from models.conversation import ConversationSession, ConversationMemory  # NOUVEAUX
from sqlalchemy import create_engine

engine = create_engine('sqlite:///nurosync.db', echo=False)

print("🔄 Mise à jour de la base de données...")
print("Ajout des tables de conversation...")

# Créer toutes les tables
Base.metadata.create_all(bind=engine)

# Vérifier
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"✅ Tables disponibles: {', '.join(tables)}")
print("\nNouvelles tables ajoutées:")
print("  - conversation_sessions (sessions de chat)")
print("  - conversation_memories (mémoire à long terme)")