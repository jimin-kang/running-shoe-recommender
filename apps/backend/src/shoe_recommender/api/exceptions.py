"""
Global exception handler for the application.

This file specifies the execeptions that should be dealt with at a global level, and how the application should respond to them.

For more on handling exceptions:
- https://fastapi.tiangolo.com/tutorial/handling-errors/
- https://medium.com/delivus/exception-handling-best-practices-in-python-a-fastapi-perspective-98ede2256870
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from shoe_recommender.schemas.exception import BaseAppException, RecommenderNotInitialized
from sqlalchemy.exc import OperationalError

# # TODO: add logging
# import logging
# logger = logging.getLogger(__name__)


async def database_connection_error(request, exc):
    """
    Global exception handler to handle database failures.
    
    This will be invoked for all requests that depend on the DB which result in an OperationalError.
    
    Args:
        request (Request): _description_
        exc (OperationalError): _description_

    Returns:
        _type_: _description_
    """
    # logger.exception("Database operation failed")
    print("Database operation failed")

    return JSONResponse(
        status_code=503,
        content={
            "detail": "The database is temporarily unavailable. Please try again later."
        },
    )
    
async def recommender_not_ready_handler(request, exc):
    """
    Exception handler invoked when the RecommendationService isn't ready to generate recommendations
    (due to failure to load shoe catalog stats).

    Args:
        request (Request): _description_
        exc (RecommenderNotReadyError): _description_

    Returns:
        _type_: _description_
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )
    
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Log `exc` here so you don't lose debugging details
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": f"An unexpected error occurred: {str(exc)}",
            "path": request.url.path,
        },
    )

    
def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(OperationalError, database_connection_error)
    app.add_exception_handler(RecommenderNotInitialized, recommender_not_ready_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    
