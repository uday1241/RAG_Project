class SystemError(Exception):
    """Base exception for system-wide errors."""
    pass

class DocumentParseError(SystemError):
    """Raised when parsing a document fails."""
    pass

class DatabaseConnectionError(SystemError):
    """Raised when the vector database connection fails."""
    pass
