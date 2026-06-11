class LLMError(Exception):
    """Base exception for LLM-related errors"""
    pass


class LLMAPIError(LLMError):
    """API call failed"""
    pass


class LLMRateLimitError(LLMError):
    """Rate limit exceeded"""
    pass


class LLMInvalidResponseError(LLMError):
    """LLM returned invalid response"""
    pass


class LLMTimeoutError(LLMError):
    """LLM request timed out"""
    pass
