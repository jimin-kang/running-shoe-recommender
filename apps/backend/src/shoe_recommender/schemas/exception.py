class BaseAppException(Exception):
    """Base exception for our application"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class RecommenderNotInitialized(BaseAppException):
    """Raised when the RecommendationService hasn't been initialized"""
    def __init__(self, message: str):
        super().__init__(message, status_code=503)

# class ValidationException(BaseAppException):
#     """Raised when input validation fails"""
#     def __init__(self, message: str):
#         super().__init__(message, status_code=400)