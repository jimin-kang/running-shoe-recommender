from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from shoe_recommender.database.connection import engine

router = APIRouter(
    prefix="/api/health",
    tags=["health"],
)


@router.get("/live")
def liveness_check():
    """
    Check if the app is alive.

    Returns:
        _type_: _description_
    """
    return {"status": "alive"}


@router.get("/ready")
def readiness_check():
    """
    Check if the app can connect to the DB.
    
    If the DB is down, all requests should return a 503 indicating failure to connect to the DB.
    
    Returns:
        _type_: _description_
    """
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"status": "ready"}

    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unavailable",
                "reason": "Database connection failed",
            },
        )