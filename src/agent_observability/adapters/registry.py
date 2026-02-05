"""
Adapter registry for framework auto-detection.
"""

import sys
from typing import List, Optional, Type

from .base import FrameworkAdapter


class AdapterRegistry:
    """
    Registry for framework adapters.
    
    Manages adapter lifecycle and auto-detection of installed frameworks.
    """
    
    def __init__(self, tracer: Optional[any] = None):
        self.tracer = tracer
        self._adapters: List[FrameworkAdapter] = []
        self._installed_adapters: List[FrameworkAdapter] = []
    
    def register(self, adapter_class: Type[FrameworkAdapter]):
        """
        Register an adapter class.
        
        Args:
            adapter_class: Adapter class to register
        """
        if not issubclass(adapter_class, FrameworkAdapter):
            raise TypeError(f"{adapter_class} must extend FrameworkAdapter")
        
        adapter = adapter_class(tracer=self.tracer)
        self._adapters.append(adapter)
    
    def install_all(self):
        """
        Install all available adapters.
        
        Only installs adapters whose frameworks are actually imported.
        """
        for adapter in self._adapters:
            if adapter.is_available() and adapter.is_compatible():
                try:
                    adapter.install()
                    self._installed_adapters.append(adapter)
                    print(f"✅ Installed {adapter.name} adapter")
                except Exception as e:
                    print(f"⚠️ Failed to install {adapter.name} adapter: {e}")
    
    def uninstall_all(self):
        """Uninstall all adapters (for cleanup/testing)."""
        for adapter in self._installed_adapters:
            try:
                adapter.uninstall()
            except Exception as e:
                print(f"⚠️ Failed to uninstall {adapter.name} adapter: {e}")
        
        self._installed_adapters.clear()
    
    def get_installed_frameworks(self) -> List[str]:
        """Get list of installed framework names."""
        return [adapter.name for adapter in self._installed_adapters]


def auto_detect_adapters(tracer: Optional[any] = None) -> AdapterRegistry:
    """
    Auto-detect and install framework adapters.
    
    Scans for installed frameworks and loads appropriate adapters.
    
    Args:
        tracer: Optional Tracer instance
        
    Returns:
        AdapterRegistry with installed adapters
    """
    registry = AdapterRegistry(tracer=tracer)
    
    # Register available adapters
    # CrewAI
    try:
        from .crewai import CrewAIAdapter
        registry.register(CrewAIAdapter)
    except ImportError:
        pass
    
    # AutoGen
    try:
        from .autogen import AutoGenAdapter
        registry.register(AutoGenAdapter)
    except ImportError:
        pass
    
    # Install all available adapters
    registry.install_all()
    
    return registry
