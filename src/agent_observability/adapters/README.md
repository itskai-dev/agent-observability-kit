# Framework Adapters

**Universal observability for any agent framework**

## Overview

The adapter system allows Agent Observability Kit to work with multiple agent frameworks through a unified interface. Each framework has a dedicated adapter that translates framework-specific events into universal trace spans.

## Architecture

```
AdapterRegistry
    ├── auto_detect_adapters()  # Scan for frameworks
    ├── register(adapter)        # Add new adapter
    └── install_all()            # Activate all adapters
         ├── CrewAIAdapter       # CrewAI instrumentation
         ├── AutoGenAdapter      # AutoGen instrumentation
         └── [Your Adapter]      # Custom framework
```

## Available Adapters

### CrewAI Adapter

**File:** `crewai.py`

**Hooks:**
- `Task.execute()` → Captures task execution
- `Crew.kickoff()` → Captures multi-agent coordination

**Usage:**
```python
from agent_observability import init_tracer

tracer = init_tracer(agent_id="my-crew")
# CrewAI automatically detected and instrumented!

crew.kickoff()  # ← Automatically traced
```

[→ Full Guide](../../../../docs/integrations/crewai.md)

### AutoGen Adapter

**File:** `autogen.py`

**Hooks:**
- `ConversableAgent.send()` → Captures message sending
- `ConversableAgent.receive()` → Captures message receiving
- `GroupChat.run()` → Captures multi-agent conversations

**Usage:**
```python
from agent_observability import init_tracer

tracer = init_tracer(agent_id="my-autogen")
# AutoGen automatically detected and instrumented!

user.initiate_chat(assistant, message="...")  # ← Automatically traced
```

[→ Full Guide](../../../../docs/integrations/autogen.md)

## Adding a New Adapter

### Step 1: Create Adapter Class

```python
from agent_observability.adapters.base import FrameworkAdapter
from agent_observability.span import SpanType

class MyFrameworkAdapter(FrameworkAdapter):
    name = "my_framework"
    supported_versions = ">=1.0.0"
    
    def is_available(self) -> bool:
        """Check if framework is imported."""
        return "my_framework" in sys.modules
    
    def install(self):
        """Install hooks into framework."""
        if self._installed:
            return
        
        # Monkey-patch framework methods
        original_method = MyFramework.some_method
        
        def traced_method(*args, **kwargs):
            span = self.tracer.start_span(
                name="My Framework Operation",
                span_type=SpanType.WORKFLOW_STEP,
            )
            
            try:
                result = original_method(*args, **kwargs)
                self.tracer.end_span(span, outputs={"result": result})
                return result
            except Exception as e:
                self.tracer.end_span(span, error=e)
                raise
        
        MyFramework.some_method = traced_method
        self._installed = True
    
    def uninstall(self):
        """Remove hooks (restore original methods)."""
        # Restore original methods here
        self._installed = False
```

### Step 2: Register in Auto-Detection

Edit `registry.py`:

```python
def auto_detect_adapters(tracer):
    registry = AdapterRegistry(tracer=tracer)
    
    # Add your adapter
    try:
        from .my_framework import MyFrameworkAdapter
        registry.register(MyFrameworkAdapter)
    except ImportError:
        pass
    
    registry.install_all()
    return registry
```

### Step 3: Document Your Adapter

Create `docs/integrations/my_framework.md`:

```markdown
# MyFramework Integration Guide

## Overview

The MyFramework adapter provides automatic tracing for...

## Quick Start

\`\`\`python
from agent_observability import init_tracer

tracer = init_tracer(agent_id="my-system")
# MyFramework automatically detected!
\`\`\`

## What Gets Captured

- Feature 1
- Feature 2
- Feature 3

[... rest of guide ...]
```

### Step 4: Add Tests

Create `tests/test_my_framework.py`:

```python
import unittest
from agent_observability.adapters.my_framework import MyFrameworkAdapter

class TestMyFrameworkAdapter(unittest.TestCase):
    def test_is_available(self):
        adapter = MyFrameworkAdapter()
        # Test detection logic
    
    def test_install(self):
        # Test instrumentation
        pass
```

## Design Principles

### 1. Non-Invasive Instrumentation

**Use monkey-patching, not framework modifications:**

```python
# ✅ Good - monkey patch
original_method = Framework.method
Framework.method = traced_method

# ❌ Bad - requires framework changes
class Framework:
    def method(self, tracer):  # Extra parameter
        ...
```

### 2. Graceful Degradation

**Handle missing frameworks gracefully:**

```python
try:
    from my_framework import SomeClass
    FRAMEWORK_AVAILABLE = True
except ImportError:
    FRAMEWORK_AVAILABLE = False
    SomeClass = None

class MyAdapter(FrameworkAdapter):
    def is_available(self):
        return FRAMEWORK_AVAILABLE and "my_framework" in sys.modules
```

### 3. Universal Span Types

**Use existing span types when possible:**

```python
# ✅ Good - use existing types
span_type = SpanType.WORKFLOW_STEP

# ⚠️ Only if truly needed
span_type = SpanType.MY_CUSTOM_TYPE  # Add to span.py
```

### 4. Performance First

**Minimize overhead:**

```python
# ✅ Good - lightweight
span = tracer.start_span(name="Task")

# ❌ Bad - heavy serialization
span = tracer.start_span(
    inputs=serialize_entire_object(obj)  # Slow!
)

# ✅ Better - selective capture
span = tracer.start_span(
    inputs={"key_field": obj.key_field}  # Fast!
)
```

### 5. Truncate Long Values

**Prevent memory bloat:**

```python
# ✅ Good
message = str(msg)[:200] + "..." if len(str(msg)) > 200 else str(msg)

# ❌ Bad - unbounded
inputs={"message": msg}  # Could be 10MB!
```

## Testing Your Adapter

### Unit Tests

```python
# Test availability detection
def test_is_available(self):
    adapter = MyAdapter()
    self.assertTrue(adapter.is_available())

# Test installation
def test_install(self):
    adapter = MyAdapter()
    adapter.install()
    self.assertTrue(adapter._installed)

# Test uninstallation
def test_uninstall(self):
    adapter = MyAdapter()
    adapter.install()
    adapter.uninstall()
    self.assertFalse(adapter._installed)
```

### Integration Tests

```python
# Test actual framework integration
def test_captures_spans(self):
    tracer = init_tracer(agent_id="test")
    
    # Run framework code
    result = my_framework.do_something()
    
    # Verify span captured
    spans = tracer.storage.get_spans(...)
    self.assertEqual(len(spans), 1)
```

### Performance Tests

```python
# Ensure <1% overhead
def test_performance(self):
    import time
    
    # Without tracing
    start = time.time()
    for _ in range(100):
        framework.method()
    baseline = time.time() - start
    
    # With tracing
    tracer = init_tracer(agent_id="perf")
    start = time.time()
    for _ in range(100):
        framework.method()
    traced = time.time() - start
    
    overhead = (traced - baseline) / baseline
    self.assertLess(overhead, 0.01)  # <1%
```

## Contribution Guidelines

**We welcome new adapters!**

1. **Open an issue** first to discuss the framework
2. **Follow design principles** above
3. **Include documentation** (integration guide)
4. **Add tests** (unit + integration)
5. **Measure performance** (<1% overhead)
6. **Submit PR** with all deliverables

**Need help?** Join our [Discord](https://discord.gg/openclaw) or open a GitHub issue.

## Roadmap

**Planned Adapters:**

- [ ] LangGraph (Q1 2026)
- [ ] LlamaIndex (Q1 2026)
- [ ] Semantic Kernel (Q2 2026)
- [ ] Haystack (Q2 2026)
- [ ] Custom agents (ongoing)

**Community Requested:**

- AutoGPT
- BabyAGI
- MetaGPT

**Vote:** Comment on [GitHub Discussion](https://github.com/reflectt/agent-observability-kit/discussions)

## Support

**Issues?** [GitHub Issues](https://github.com/reflectt/agent-observability-kit/issues)

**Questions?** [Discord](https://discord.gg/openclaw)

**Contributions?** [Contributing Guide](../../../../../CONTRIBUTING.md)
