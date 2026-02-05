"""
Framework adapters for universal observability.

Adapters allow Agent Observability Kit to work with multiple agent frameworks
through a unified interface.
"""

from .base import FrameworkAdapter
from .registry import AdapterRegistry, auto_detect_adapters

__all__ = [
    "FrameworkAdapter",
    "AdapterRegistry",
    "auto_detect_adapters",
]
