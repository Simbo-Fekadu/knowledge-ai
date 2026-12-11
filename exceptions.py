

class LLMError(Exception):
    """Base exception for AI service failures."""
    pass


class LLMUnavailableError(LLMError):
    """The model server is unavailable"""
    pass

class LLMTimeoutError(LLMError):
    """The inference operation timed out."""
    pass

class LLMResponseError(LLMError):
    """The model server returned an invalid response."""
    pass