"""Continuity — memory with consent (ContextCon prototype)."""
from .service import ContinuityService, ConsentRequired
from .mock_store import MockMemoryStore
__all__ = ["ContinuityService", "ConsentRequired", "MockMemoryStore"]
