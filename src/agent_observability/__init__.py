"""
Agent Observability Kit - Universal Agent Tracing

Framework-agnostic observability for AI agents.
Works with LangChain, CrewAI, AutoGen, and custom frameworks.
"""

from .tracer import Tracer, observe, trace, get_current_trace, init_tracer, get_tracer
from .storage import TraceStorage, FileStorage
from .span import Span, SpanType, SpanStatus

__version__ = "0.2.0"  # Phase 1: Multi-framework support
__all__ = [
    "Tracer",
    "observe",
    "trace",
    "get_current_trace",
    "init_tracer",
    "get_tracer",
    "TraceStorage",
    "FileStorage",
    "Span",
    "SpanType",
    "SpanStatus",
]
