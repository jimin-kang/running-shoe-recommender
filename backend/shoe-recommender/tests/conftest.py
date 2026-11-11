from typing import Generator

from fastapi.testclient import TestClient
import pytest
from shoe_recommender.database.connection import get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from shoe_recommender.main import app

from shoe_recommender.database.models import Base


@pytest.fixture(scope="session")
def test_engine():
    """
    Yield a DB engine to a file-based SQLite DB.
    Creates all tables before yielding the engine and drops all tables once the session is closed.

    Yields:
        _type_: _description_
    """
    engine = create_engine(
        "sqlite:///./test.db",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def mock_db_session(test_engine) -> Generator[Session, None, None]:
    """
    Fixture to yield a session to a mock in-memory SQLite DB.
    
    Yields:
        _type_: _description_
    """   
    session_factory = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )
    with session_factory() as session:
        yield session


@pytest.fixture(scope="function")
def client(test_engine) -> Generator[TestClient, None, None]:
    """
    Fixture to override our production database injector with our test DB injector.
    
    Allows us to test against our test in-memory SQLite DB.

    Yields:
        _type_: _description_
    """
        
    # Override the production database injector w/ the test injector
    session_factory = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )
    def override_get_db():
        with session_factory() as session:
            yield session
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
        
    # Clear the overrides after the test finishes so production logic isn't broken
    app.dependency_overrides.clear()


def drop_and_create_schema(test_engine):
    """
    Drop existing tables & define the DB schema.
    """
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
        
