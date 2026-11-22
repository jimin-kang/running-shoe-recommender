from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from shoe_recommender.config import settings
from shoe_recommender.database.models import Base

# Establish DB connection
# settings.database_path.parent.mkdir(
#     parents=True,
#     exist_ok=True,
# )
engine = create_engine(
    str(settings.DATABASE_URL),
    pool_pre_ping=True,
    connect_args={
        # "check_same_thread": False, # SQLITE only: ensure database connection can be shared across threads
        "connect_timeout": 5, # timeout period to wait for the DB API driver to establish a connection
    }, 
    pool_timeout=5, # timeout period to wait for an available connection in the pool
    # echo=True # print SQL statements that are executed
)

# Create sessionmaker to handle transactions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

def create_database() -> None:
    """
    Create DB tables.
    """
    Base.metadata.create_all(bind=engine)
    
def get_db() -> Generator[Session]:
    """
    Yields a database session
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()