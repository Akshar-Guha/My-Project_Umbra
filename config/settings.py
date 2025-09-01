"""
Do not define a second settings class here.
This module re-exports the unified settings object from src.core.config to maintain
backward compatibility for code importing config.settings while enforcing a single
source of truth for configuration across the platform.
"""
from src.core.config import settings  # noqa: F401
