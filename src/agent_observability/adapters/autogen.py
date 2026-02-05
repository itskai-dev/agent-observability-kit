"""
AutoGen adapter for automatic observability.

Hooks into AutoGen's ConversableAgent to capture:
- Multi-agent conversations
- Message passing between agents
- State changes
- Tool usage
"""

import sys
from typing import Any, Optional
import functools

from .base import FrameworkAdapter
from ..span import SpanType

try:
    from autogen import ConversableAgent, GroupChat
    AUTOGEN_AVAILABLE = True
except ImportError:
    AUTOGEN_AVAILABLE = False
    ConversableAgent = None
    GroupChat = None


class AutoGenAdapter(FrameworkAdapter):
    """
    AutoGen framework adapter.
    
    Automatically instruments AutoGen agents for observability.
    
    Usage:
        from agent_observability import init_tracer
        from agent_observability.adapters.autogen import AutoGenAdapter
        
        tracer = init_tracer(agent_id="my-autogen-system")
        adapter = AutoGenAdapter(tracer=tracer)
        adapter.install()
        
        # Now all AutoGen agent communication is automatically traced!
    """
    
    name = "autogen"
    supported_versions = ">=0.2.0"
    
    def is_available(self) -> bool:
        """Check if AutoGen is imported."""
        return AUTOGEN_AVAILABLE and "autogen" in sys.modules
    
    def install(self):
        """Install hooks into AutoGen."""
        if not AUTOGEN_AVAILABLE:
            raise RuntimeError("AutoGen is not installed")
        
        if self._installed:
            return
        
        from ..tracer import get_tracer
        if self.tracer is None:
            self.tracer = get_tracer()
        
        # Set framework identifier
        self.tracer.framework = "autogen"
        
        # Hook into agent message sending
        self._patch_agent_send()
        
        # Hook into agent message receiving
        self._patch_agent_receive()
        
        # Hook into group chat (if available)
        if GroupChat:
            self._patch_group_chat()
        
        self._installed = True
    
    def uninstall(self):
        """Remove hooks from AutoGen."""
        if not self._installed:
            return
        
        # Restore original methods
        if "agent_send" in self._original_methods:
            ConversableAgent.send = self._original_methods["agent_send"]
        
        if "agent_receive" in self._original_methods:
            ConversableAgent.receive = self._original_methods["agent_receive"]
        
        if GroupChat and "group_chat_run" in self._original_methods:
            GroupChat.run = self._original_methods["group_chat_run"]
        
        self._installed = False
    
    def _patch_agent_send(self):
        """Patch ConversableAgent.send() to capture message sending."""
        original_send = ConversableAgent.send
        self._original_methods["agent_send"] = original_send
        
        adapter = self
        
        @functools.wraps(original_send)
        def traced_send(agent_self, message, recipient, *args, **kwargs):
            # Extract agent info
            sender_name = getattr(agent_self, "name", "Unknown sender")
            recipient_name = getattr(recipient, "name", "Unknown recipient")
            
            # Truncate message for readability
            message_str = str(message)
            message_preview = message_str[:200] + "..." if len(message_str) > 200 else message_str
            
            # Start span for message handoff
            span = adapter.tracer.start_span(
                name=f"{sender_name} → {recipient_name}",
                span_type=SpanType.MULTI_AGENT_HANDOFF,
                inputs={
                    "sender": sender_name,
                    "recipient": recipient_name,
                    "message": message_preview,
                },
                metadata={
                    "framework": "autogen",
                    "message_type": type(message).__name__,
                },
            )
            
            try:
                # Send message
                response = original_send(agent_self, message, recipient, *args, **kwargs)
                
                # Complete span
                adapter.tracer.end_span(
                    span,
                    outputs={"sent": True},
                )
                
                return response
                
            except Exception as e:
                adapter.tracer.end_span(span, error=e)
                raise
        
        ConversableAgent.send = traced_send
    
    def _patch_agent_receive(self):
        """Patch ConversableAgent.receive() to capture message receiving."""
        original_receive = ConversableAgent.receive
        self._original_methods["agent_receive"] = original_receive
        
        adapter = self
        
        @functools.wraps(original_receive)
        def traced_receive(agent_self, message, sender, *args, **kwargs):
            # Extract agent info
            receiver_name = getattr(agent_self, "name", "Unknown receiver")
            sender_name = getattr(sender, "name", "Unknown sender")
            
            # Truncate message
            message_str = str(message)
            message_preview = message_str[:200] + "..." if len(message_str) > 200 else message_str
            
            # Start span for message receipt
            span = adapter.tracer.start_span(
                name=f"{receiver_name} ← {sender_name}",
                span_type=SpanType.AGENT_DECISION,
                inputs={
                    "receiver": receiver_name,
                    "sender": sender_name,
                    "message": message_preview,
                },
                metadata={
                    "framework": "autogen",
                    "message_type": type(message).__name__,
                },
            )
            
            try:
                # Receive and process message
                result = original_receive(agent_self, message, sender, *args, **kwargs)
                
                # Complete span
                adapter.tracer.end_span(
                    span,
                    outputs={"processed": True},
                )
                
                return result
                
            except Exception as e:
                adapter.tracer.end_span(span, error=e)
                raise
        
        ConversableAgent.receive = traced_receive
    
    def _patch_group_chat(self):
        """Patch GroupChat for multi-agent conversation tracking."""
        if not GroupChat:
            return
        
        original_run = GroupChat.run
        self._original_methods["group_chat_run"] = original_run
        
        adapter = self
        
        @functools.wraps(original_run)
        def traced_run(chat_self, *args, **kwargs):
            # Extract group chat info
            agents = []
            if hasattr(chat_self, "agents"):
                agents = [
                    getattr(agent, "name", "Unknown")
                    for agent in chat_self.agents or []
                ]
            
            max_round = getattr(chat_self, "max_round", "Unknown")
            
            # Start root trace for group chat
            trace_id = adapter.tracer.start_trace(
                name=f"GroupChat: {len(agents)} agents, max {max_round} rounds",
                metadata={
                    "framework": "autogen",
                    "agents": agents,
                    "max_round": max_round,
                },
            )
            
            try:
                # Run group chat
                result = original_run(chat_self, *args, **kwargs)
                
                # End trace
                adapter.tracer.end_trace()
                
                return result
                
            except Exception as e:
                adapter.tracer.end_trace()
                raise
        
        GroupChat.run = traced_run
