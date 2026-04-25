class IngestionError(Exception):
    pass

class ValidationError(IngestionError):
    pass

class MappingError(IngestionError):
    pass

class DatabaseError(IngestionError):
    pass

__all__ = [
    "IngestionError",
    "ValidationError",
    "MappingError",
    "DatabaseError",
]