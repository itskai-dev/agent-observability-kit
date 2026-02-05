"""
Tests for framework adapters.

Tests adapter lifecycle, auto-detection, and framework instrumentation.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys

from agent_observability import init_tracer
from agent_observability.adapters.base import FrameworkAdapter
from agent_observability.adapters.registry import AdapterRegistry, auto_detect_adapters


class TestAdapterBase(unittest.TestCase):
    """Test base adapter functionality."""
    
    def test_adapter_interface(self):
        """Test that FrameworkAdapter defines required interface."""
        # Should be abstract
        with self.assertRaises(TypeError):
            FrameworkAdapter()
    
    def test_adapter_attributes(self):
        """Test adapter has required attributes."""
        class TestAdapter(FrameworkAdapter):
            def install(self):
                pass
            def uninstall(self):
                pass
            def is_available(self):
                return True
        
        adapter = TestAdapter()
        self.assertEqual(adapter.name, "unknown")
        self.assertEqual(adapter.supported_versions, "*")
        self.assertFalse(adapter._installed)


class TestAdapterRegistry(unittest.TestCase):
    """Test adapter registry functionality."""
    
    def setUp(self):
        """Create test adapter for registration."""
        class MockAdapter(FrameworkAdapter):
            name = "mock_framework"
            
            def install(self):
                self._installed = True
            
            def uninstall(self):
                self._installed = False
            
            def is_available(self):
                return True
        
        self.MockAdapter = MockAdapter
    
    def test_register_adapter(self):
        """Test adapter registration."""
        registry = AdapterRegistry()
        registry.register(self.MockAdapter)
        
        self.assertEqual(len(registry._adapters), 1)
        self.assertEqual(registry._adapters[0].name, "mock_framework")
    
    def test_install_all(self):
        """Test installing all available adapters."""
        registry = AdapterRegistry()
        registry.register(self.MockAdapter)
        
        registry.install_all()
        
        self.assertEqual(len(registry._installed_adapters), 1)
        self.assertTrue(registry._installed_adapters[0]._installed)
    
    def test_uninstall_all(self):
        """Test uninstalling all adapters."""
        registry = AdapterRegistry()
        registry.register(self.MockAdapter)
        registry.install_all()
        
        registry.uninstall_all()
        
        self.assertEqual(len(registry._installed_adapters), 0)
    
    def test_get_installed_frameworks(self):
        """Test getting list of installed frameworks."""
        registry = AdapterRegistry()
        registry.register(self.MockAdapter)
        registry.install_all()
        
        frameworks = registry.get_installed_frameworks()
        self.assertEqual(frameworks, ["mock_framework"])
    
    def test_skip_unavailable_adapters(self):
        """Test that unavailable adapters are skipped."""
        class UnavailableAdapter(FrameworkAdapter):
            name = "unavailable"
            
            def install(self):
                self._installed = True
            
            def uninstall(self):
                pass
            
            def is_available(self):
                return False
        
        registry = AdapterRegistry()
        registry.register(UnavailableAdapter)
        registry.install_all()
        
        # Should not be installed
        self.assertEqual(len(registry._installed_adapters), 0)


class TestCrewAIAdapter(unittest.TestCase):
    """Test CrewAI adapter (mocked)."""
    
    def test_crewai_import(self):
        """Test CrewAI adapter can be imported."""
        try:
            from agent_observability.adapters.crewai import CrewAIAdapter
            self.assertEqual(CrewAIAdapter.name, "crewai")
        except ImportError as e:
            self.skipTest(f"CrewAI adapter not available: {e}")
    
    @patch('openclaw_observability.adapters.crewai.CREWAI_AVAILABLE', False)
    def test_crewai_not_available(self):
        """Test adapter handles missing CrewAI gracefully."""
        from agent_observability.adapters.crewai import CrewAIAdapter
        
        adapter = CrewAIAdapter()
        self.assertFalse(adapter.is_available())
    
    @patch('openclaw_observability.adapters.crewai.CREWAI_AVAILABLE', True)
    @patch('openclaw_observability.adapters.crewai.sys.modules', {'crewai': Mock()})
    def test_crewai_available(self):
        """Test adapter detects CrewAI when available."""
        from agent_observability.adapters.crewai import CrewAIAdapter
        
        adapter = CrewAIAdapter()
        self.assertTrue(adapter.is_available())


class TestAutoGenAdapter(unittest.TestCase):
    """Test AutoGen adapter (mocked)."""
    
    def test_autogen_import(self):
        """Test AutoGen adapter can be imported."""
        try:
            from agent_observability.adapters.autogen import AutoGenAdapter
            self.assertEqual(AutoGenAdapter.name, "autogen")
        except ImportError as e:
            self.skipTest(f"AutoGen adapter not available: {e}")
    
    @patch('openclaw_observability.adapters.autogen.AUTOGEN_AVAILABLE', False)
    def test_autogen_not_available(self):
        """Test adapter handles missing AutoGen gracefully."""
        from agent_observability.adapters.autogen import AutoGenAdapter
        
        adapter = AutoGenAdapter()
        self.assertFalse(adapter.is_available())
    
    @patch('openclaw_observability.adapters.autogen.AUTOGEN_AVAILABLE', True)
    @patch('openclaw_observability.adapters.autogen.sys.modules', {'autogen': Mock()})
    def test_autogen_available(self):
        """Test adapter detects AutoGen when available."""
        from agent_observability.adapters.autogen import AutoGenAdapter
        
        adapter = AutoGenAdapter()
        self.assertTrue(adapter.is_available())


class TestAutoDetection(unittest.TestCase):
    """Test framework auto-detection."""
    
    def test_auto_detect_no_frameworks(self):
        """Test auto-detection with no frameworks installed."""
        # Mock out all framework imports
        with patch('openclaw_observability.adapters.crewai.CREWAI_AVAILABLE', False), \
             patch('openclaw_observability.adapters.autogen.AUTOGEN_AVAILABLE', False):
            
            registry = auto_detect_adapters()
            
            # Should return empty registry (no frameworks)
            self.assertEqual(len(registry.get_installed_frameworks()), 0)
    
    def test_tracer_auto_detection(self):
        """Test that tracer auto-detects frameworks on initialization."""
        tracer = init_tracer(agent_id="test", auto_detect_frameworks=True)
        
        # Should have adapter registry
        self.assertIsNotNone(tracer.adapter_registry)
        
        # Framework should be set based on what's available
        # (Will be None, single framework, or "multi")
        frameworks = tracer.get_installed_frameworks()
        self.assertIsInstance(frameworks, list)
    
    def test_tracer_no_auto_detection(self):
        """Test disabling auto-detection."""
        tracer = init_tracer(agent_id="test", auto_detect_frameworks=False)
        
        # Should not have adapter registry
        self.assertIsNone(tracer.adapter_registry)


class TestMultiFramework(unittest.TestCase):
    """Test multi-framework support."""
    
    def test_multi_framework_detection(self):
        """Test that tracer sets framework='multi' when multiple detected."""
        # Mock multiple frameworks available
        class MockAdapter1(FrameworkAdapter):
            name = "framework1"
            def install(self): self._installed = True
            def uninstall(self): pass
            def is_available(self): return True
        
        class MockAdapter2(FrameworkAdapter):
            name = "framework2"
            def install(self): self._installed = True
            def uninstall(self): pass
            def is_available(self): return True
        
        registry = AdapterRegistry()
        registry.register(MockAdapter1)
        registry.register(MockAdapter2)
        registry.install_all()
        
        # Should have both frameworks
        frameworks = registry.get_installed_frameworks()
        self.assertEqual(len(frameworks), 2)
        self.assertIn("framework1", frameworks)
        self.assertIn("framework2", frameworks)


class TestPerformance(unittest.TestCase):
    """Test adapter performance overhead."""
    
    def test_adapter_installation_fast(self):
        """Test that adapter installation is fast (<100ms)."""
        import time
        
        start = time.time()
        tracer = init_tracer(agent_id="perf-test")
        elapsed = (time.time() - start) * 1000  # ms
        
        # Should be nearly instant
        self.assertLess(elapsed, 100, "Adapter installation too slow")


if __name__ == "__main__":
    unittest.main()
