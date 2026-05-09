"""Custom exceptions."""
from __future__ import annotations

class AppError(Exception):
    """Base application error."""
    pass

class ProcessingError(AppError):
    """Error during processing."""
    pass

class ValidationError(AppError):
    """Validation error."""
    pass

class ConfigError(AppError):
    """Configuration error."""
    pass
