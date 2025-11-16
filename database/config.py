from sqlmodel import SQLModel, create_engine, Session
from config import settings

# Create Engine
engine = create_engine(settings.DATABASE_URL, echo=True)

def create_db_and_tables():
    """Create database tables based on the defined models."""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Get a new database session."""
    with Session(engine) as session:
        yield session