class AppException(Exception):

    def __init__(
        self,
        message: str,
        status_code: int,
        error_code: str
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code

        super().__init__(message)


class SessionNotFoundError(AppException):

    def __init__(self):
        super().__init__(
            message="Session not found or expired.",
            status_code=404,
            error_code="SESSION_NOT_FOUND"
        )


class InvalidPDFError(AppException):

    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=400,
            error_code="INVALID_PDF"
        )


class AIServiceError(AppException):

    def __init__(self):
        super().__init__(
            message="AI service is temporarily unavailable. Please try again.",
            status_code=502,
            error_code="AI_SERVICE_ERROR"
        )