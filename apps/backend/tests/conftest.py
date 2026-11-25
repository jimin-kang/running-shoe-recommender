import statistics
from collections.abc import Generator
from contextlib import asynccontextmanager

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from shoe_recommender.api.recommendations import \
    router as recommendations_router
from shoe_recommender.api.shoes import router as shoes_router
from shoe_recommender.database.connection import get_db
from shoe_recommender.database.models import Base
from shoe_recommender.database.models.brand import Brand
from shoe_recommender.database.models.shoe import Shoe
from shoe_recommender.database.models.shoe_stats import (FeatureStats,
                                                         ShoeFeatureStats)
from shoe_recommender.services.recommender import RecommendationService
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from starlette.types import Lifespan


@pytest.fixture
def test_engine(tmp_path):
    """
    Yield a DB engine to an in-memory SQLite DB.

    Yields:
        _type_: _description_
    """
    database_path = tmp_path / "test.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    yield engine

    engine.dispose()


@pytest.fixture(scope="function")
def mock_db_session(test_engine) -> Generator[Session]:
    """
    Fixture to yield a session to the mock in-memory SQLite DB.
    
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

    
def create_test_lifespan(test_engine, mock_db_session) -> Lifespan:
    """
    Create the lifespan for the test app instance.\n
    Includes creating the tables for our test DB and initializing the RecommendationService.

    Args:
        test_engine (_type_): _description_
        mock_db_session (_type_): _description_

    Returns:
        _type_: _description_

    Yields:
        _type_: _description_
    """
    
    @asynccontextmanager
    async def test_lifespan(app: FastAPI):
        # Initialize the DB schema
        drop_and_create_schema(test_engine)
        
        # Populate the DB & init the Recommender
        shoes, shoe_catalog_stats = create_mock_shoe_db(mock_db_session)
        app.state.recommender = RecommendationService()
        app.state.recommender.initialize(shoe_stats=shoe_catalog_stats)
        app.state.shoes = shoes
        app.state.shoe_catalog_stats = shoe_catalog_stats

        yield
    
    return test_lifespan
    
    
@pytest.fixture
def test_app(test_engine, mock_db_session) -> FastAPI:
    """
    Create a test application that uses our mock database.

    Returns:
        FastAPI: _description_
    """
    test_lifespan = create_test_lifespan(test_engine, mock_db_session)
    test_app = FastAPI(lifespan=test_lifespan)    
    
    test_app.include_router(shoes_router)
    test_app.include_router(recommendations_router)
    
    return test_app


@pytest.fixture
def client(test_app, test_engine) -> Generator[TestClient]:
    """
    Fixture to yield a test client that connects to our test DB.
    
    Yields:
        _type_: _description_
    """    

    # Override the production database injector w/ the test injector
    def override_get_db():
        with Session(test_engine) as session:
            yield session
    
    test_app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(test_app) as test_client:
        yield test_client
        
    # Clear the overrides after the test finishes so production logic isn't broken
    test_app.dependency_overrides.clear()



def drop_and_create_schema(test_engine):
    """
    Drop existing tables & define the DB schema.
    """
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def reset_database(engine: Engine) -> None:
    """
    Drops and recreates all tables.

    Args:
        engine: SQLAlchemy database engine.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

        
def create_mock_shoe_db(mock_db_session) -> tuple[list[Shoe], ShoeFeatureStats]:
    """
    Create mock shoe database.\n    
    Returns the shoes that were created & its corresponding shoe catalog statistics.
    """
    
    BRANDS = [
        "ASICS",
        "HOKA",
        "Saucony",
    ]

    SHOES = [
        {
            "brand": "ASICS",
            "model": "Novablast 5",
            "weight_g": 255,
            "heel_stack_mm": 42,
            "forefoot_stack_mm": 34,
            "drop_mm": 8,
            "use_case": "DAILY",
            "terrain": "road",
            "plate": "NONE",
            "responsiveness": "HIGH",
            "cushion": "HIGH"
        }, 
        {
            "brand": "HOKA",
            "model": "Clifton 10",
            "weight_g": 278,
            "heel_stack_mm": 42,
            "forefoot_stack_mm": 34,
            "drop_mm": 8,
            "use_case": "DAILY",
            "terrain": "road",
            "plate": "NONE",
            "responsiveness": "MEDIUM",
            "cushion": "HIGH"
        },
        {
            "brand": "HOKA",
            "model": "Mach 6",
            "weight_g": 232,
            "heel_stack_mm": 37,
            "forefoot_stack_mm": 32,
            "drop_mm": 5,
            "use_case": "TEMPO",
            "terrain": "road",
            "plate": "NONE",
            "responsiveness": "HIGH",
            "cushion": "MEDIUM"
        },
        {
            "brand": "Saucony",
            "model": "Endorphin Speed 5",
            "weight_g": 237,
            "heel_stack_mm": 36,
            "forefoot_stack_mm": 28,
            "drop_mm": 8,
            "use_case": "TEMPO",
            "terrain": "road",
            "plate": "NYLON",
            "responsiveness": "HIGH",
            "cushion": "LOW"
        },
        {
            "brand": "Saucony",
            "model": "Endorphin Pro 4",
            "weight_g": 212,
            "heel_stack_mm": 39.5,
            "forefoot_stack_mm": 31.5,
            "drop_mm": 8,
            "use_case": "RACE",
            "terrain": "road",
            "plate": "CARBON",
            "responsiveness": "HIGH",
            "cushion": "LOW"
        },
    ]
    
    brands = {
        name: Brand(name=name)
        for name in BRANDS
    }

    mock_db_session.add_all(brands.values())
    mock_db_session.flush()

    shoes = [
        Shoe(
            brand=brands[data["brand"]],
            model=data["model"],
            weight_g=data["weight_g"],
            heel_stack_mm=data["heel_stack_mm"],
            forefoot_stack_mm=data["forefoot_stack_mm"],
            use_case=data["use_case"],
            terrain=data["terrain"],
            plate=data["plate"],
            cushion=data["cushion"],
            responsiveness=data["responsiveness"]
        )
        for data in SHOES
    ]

    mock_db_session.add_all(shoes)
    mock_db_session.commit()
    
    shoe_catalog_weights = [shoe["weight_g"] for shoe in SHOES]
    shoe_catalog_forefoot_stacks = [shoe["forefoot_stack_mm"] for shoe in SHOES]
    shoe_catalog_heel_stacks = [shoe["heel_stack_mm"] for shoe in SHOES]
    return shoes, ShoeFeatureStats(
        weight_g=FeatureStats(
            mean=statistics.mean(shoe_catalog_weights),
            std=statistics.pstdev(shoe_catalog_weights),
            min=min(shoe_catalog_weights),
            max=max(shoe_catalog_weights),
        ),
        forefoot_stack_mm=FeatureStats(
            mean=statistics.mean(shoe_catalog_forefoot_stacks),
            std=statistics.pstdev(shoe_catalog_forefoot_stacks),
            min=min(shoe_catalog_forefoot_stacks),
            max=max(shoe_catalog_forefoot_stacks),
        ),
        heel_stack_mm=FeatureStats(
            mean=statistics.mean(shoe_catalog_heel_stacks),
            std=statistics.pstdev(shoe_catalog_heel_stacks),
            min=min(shoe_catalog_heel_stacks),
            max=max(shoe_catalog_heel_stacks),
        ),        
    )

    