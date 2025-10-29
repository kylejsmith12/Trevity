"""
Database connection and session management
Handles SQLModel engine creation and table initialization
"""
from sqlmodel import SQLModel, create_engine, Session
from config import settings


# Create database engine
# echo=True will log all SQL queries (useful for debugging)
engine = create_engine(
    settings.DATABASE_URL,
    echo=True,
    pool_pre_ping=True,  # Verify connections before using them
    pool_size=10,  # Number of connections to keep open
    max_overflow=20  # Maximum number of connections that can be created beyond pool_size
)


def create_db_and_tables():
    """
    Create all tables defined in SQLModel models
    This should be called on application startup
    """
    SQLModel.metadata.create_all(engine)
    print("✅ Database tables created successfully")


def get_session():
    """
    Dependency function to get database session
    Used with FastAPI's Depends() for automatic session management
    
    Usage in FastAPI:
        @app.get("/items")
        def get_items(session: Session = Depends(get_session)):
            # Use session here
    """
    with Session(engine) as session:
        yield session


def get_db_session():
    """
    Get a database session for use outside of FastAPI
    Useful for CLI scripts or standalone operations
    
    Usage:
        with get_db_session() as session:
            # Use session here
    """
    return Session(engine)