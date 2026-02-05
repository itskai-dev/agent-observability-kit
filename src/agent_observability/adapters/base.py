"""
Base adapter interface for framework integrations.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional


class FrameworkAdapter(ABC):
    """
    Base class for framework-specific adapters.
    
    Each framework adapter implements hooks into that framework's
    execution lifecycle, translating framework events into universal
    OpenClaw spans.
    """
    
    name: str = "unknown"
    supported_versions: str = "*"
    
    def __init__(self, tracer: Optional[Any] = None):
        """
        Initialize the adapter.
        
        Args:
            tracer: Optional Tracer instance to use. If None, uses global tracer.
        """
        self.tracer = tracer
        self._installed = False
        self._original_methods = {}
    
    @abstractmethod
    def install(self):
        """
        Install hooks into the framework.
        
        This method should monkey-patch or register callbacks with the
        framework to capture execution events.
        """
        pass
    
    @abstractmethod
    def uninstall(self):
        """
        Remove hooks from the framework.
        
        This method should restore original framework behavior,
        useful for testing or cleanup.
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the framework is available for instrumentation.
        
        Returns:
            True if the framework is imported and compatible version
        """
        pass
    
    def is_compatible(self) -> bool:
        """
        Check if the installed framework version is compatible.
        
        Returns:
            True if version is compatible, False otherwise
        """
        # For MVP, assume all versions compatible
        # In production, parse supported_versions and check
        return True
    
    def capture_span(self, event: Any) -> Optional[Any]:
        """
        Convert framework event to OpenClaw span.
        
        Args:
            event: Framework-specific event object
            
        Returns:
            Span object or None if event should be ignored
        """
        # Override in subclasses if needed
        return None
