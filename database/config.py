from sqlmodel import SQLModel, create_engine, Session
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@db:5432/fastapi_app")

# Create Engine
engine = create_engine(DATABASE_URL, echo=True)

def create_db_and_tables():
    """Create database tables based on the defined models."""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Get a new database session."""
    with Session(engine) as session:
        yield session