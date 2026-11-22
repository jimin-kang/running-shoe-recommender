from contextlib import asynccontextmanager
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from shoe_recommender.api.exceptions import register_exception_handlers
from shoe_recommender.api.recommendations import router as recommendations_router
from shoe_recommender.api.shoes import router as shoes_router
from shoe_recommender.api.health import router as health_router
from shoe_recommender.database.connection import SessionLocal, create_database, engine
from shoe_recommender.database.load_stats import load_shoe_catalog_stats
from shoe_recommender.database.seed import seed_database
from shoe_recommender.services.recommender import RecommendationService
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError



# # TODO: add logging
# logger = logging.getLogger(__name__)

def initialize_database(max_attempts: int = 3, delay: int = 1) -> bool:
    for attempt in range(1, max_attempts + 1):
        try:
            print("Connecting to DB...")
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            print("Creating & seeding DB...")
            create_database()
            seed_database()                        

            # logger.info("Database initialized successfully")
            print("Database initialized successfully")
            return True

        except SQLAlchemyError:
            # logger.exception(
            #     "Database initialization attempt %s/%s failed",
            #     attempt,
            #     max_attempts,
            # )
            print(f"Database initialization attempt {attempt}/{max_attempts} failed")

            if attempt < max_attempts:
                time.sleep(delay)

    return False


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle tasks that need to occur upon application startup and shutdown.
    
    Upon startup, we need to create our database schema, load shoe catalog stats, and create our recommendation service.

    Args:
        app (FastAPI): application instance
    """
    app.state.database_ready = initialize_database()
    app.state.recommender = RecommendationService()
    
    if not app.state.database_ready:
        # logger.error("Database initialization failed. Starting without database.")
        print("Database initialization failed. Starting without database.")
    else:    
        # Load shoe catalog stats & start Recommendation Service
        with SessionLocal() as session:
            shoe_stats = load_shoe_catalog_stats(session=session)
            app.state.recommender.initialize(shoe_stats=shoe_stats)
    
    yield
    
    # Do any cleanup here
    

# Create the app
app = FastAPI(
    title="Running Shoe Recommender",
    lifespan=lifespan,
)

# Add CORS middleware: required to accept requests from our frontend
origins = [
    "http://localhost:5173",  # Default Vite port
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all HTTP headers
)

# Expose the shoe & recommendation routes
app.include_router(shoes_router)
app.include_router(recommendations_router)
app.include_router(health_router)

register_exception_handlers(app)