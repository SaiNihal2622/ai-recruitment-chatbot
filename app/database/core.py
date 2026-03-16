from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# Determine absolute path for the database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up one level to the project root (./recruitment_assistant.db)
DEFAULT_DB_PATH = os.path.join(os.path.dirname(BASE_DIR), "recruitment_assistant.db")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Enable foreign keys for SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if "sqlite" in DATABASE_URL:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def init_db_schema():
    # Force import models to ensure they are registered with the Base
    try:
        from app.database import models
        Base.metadata.create_all(bind=engine)
        print("Schema initialization successful.")
    except Exception as e:
        print(f"Schema initialization error: {e}")

def get_db():
    # Ensure tables are created if this is first access
    # (Though lifespan should have handled it)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
