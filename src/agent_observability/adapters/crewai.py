"""
CrewAI adapter for automatic observability.

Hooks into CrewAI's Task and Crew execution to capture:
- Task execution
- Agent decisions
- Tool usage
- Multi-agent coordination
"""

import sys
from typing import Any, Optional
import functools

from .base import FrameworkAdapter
from ..span import SpanType

try:
    from crewai import Task, Agent, Crew
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False
    Task = None
    Agent = None
    Crew = None


class CrewAIAdapter(FrameworkAdapter):
    """
    CrewAI framework adapter.
    
    Automatically instruments CrewAI tasks, agents, and crews for observability.
    
    Usage:
        from agent_observability import init_tracer
        from agent_observability.adapters.crewai import CrewAIAdapter
        
        tracer = init_tracer(agent_id="my-crew")
        adapter = CrewAIAdapter(tracer=tracer)
        adapter.install()
        
        # Now all CrewAI execution is automatically traced!
    """
    
    name = "crewai"
    supported_versions = ">=0.28.0"
    
    def is_available(self) -> bool:
        """Check if CrewAI is imported."""
        return CREWAI_AVAILABLE and "crewai" in sys.modules
    
    def install(self):
        """Install hooks into CrewAI."""
        if not CREWAI_AVAILABLE:
            raise RuntimeError("CrewAI is not installed")
        
        if self._installed:
            return
        
        from ..tracer import get_tracer
        if self.tracer is None:
            self.tracer = get_tracer()
        
        # Set framework identifier
        self.tracer.framework = "crewai"
        
        # Hook into Task execution
        self._patch_task_execute()
        
        # Hook into Crew kickoff
        self._patch_crew_kickoff()
        
        self._installed = True
    
    def uninstall(self):
        """Remove hooks from CrewAI."""
        if not self._installed:
            return
        
        # Restore original methods
        if "task_execute" in self._original_methods:
            Task.execute = self._original_methods["task_execute"]
        
        if "crew_kickoff" in self._original_methods:
            Crew.kickoff = self._original_methods["crew_kickoff"]
        
        self._installed = False
    
    def _patch_task_execute(self):
        """Patch Task.execute() to capture task execution."""
        original_execute = Task.execute
        self._original_methods["task_execute"] = original_execute
        
        adapter = self
        
        @functools.wraps(original_execute)
        def traced_execute(task_self, *args, **kwargs):
            # Extract task info
            task_description = getattr(task_self, "description", "Unknown task")
            agent_role = None
            agent_tools = []
            
            if hasattr(task_self, "agent") and task_self.agent:
                agent_role = getattr(task_self.agent, "role", "Unknown agent")
                if hasattr(task_self.agent, "tools"):
                    agent_tools = [
                        tool.__name__ if hasattr(tool, "__name__") else str(tool)
                        for tool in task_self.agent.tools or []
                    ]
            
            # Start span
            span = adapter.tracer.start_span(
                name=f"Task: {task_description[:50]}...",
                span_type=SpanType.WORKFLOW_STEP,
                inputs={
                    "task": task_description,
                    "agent": agent_role,
                },
                metadata={
                    "framework": "crewai",
                    "task_type": task_self.__class__.__name__,
                    "agent_role": agent_role,
                    "tools": agent_tools,
                },
            )
            
            try:
                # Execute task
                result = original_execute(task_self, *args, **kwargs)
                
                # Complete span
                adapter.tracer.end_span(
                    span,
                    outputs={"result": str(result)[:500]},  # Truncate long results
                )
                
                return result
                
            except Exception as e:
                adapter.tracer.end_span(span, error=e)
                raise
        
        Task.execute = traced_execute
    
    def _patch_crew_kickoff(self):
        """Patch Crew.kickoff() to capture multi-agent coordination."""
        original_kickoff = Crew.kickoff
        self._original_methods["crew_kickoff"] = original_kickoff
        
        adapter = self
        
        @functools.wraps(original_kickoff)
        def traced_kickoff(crew_self, *args, **kwargs):
            # Extract crew info
            crew_agents = []
            crew_tasks = []
            
            if hasattr(crew_self, "agents"):
                crew_agents = [
                    getattr(agent, "role", "Unknown")
                    for agent in crew_self.agents or []
                ]
            
            if hasattr(crew_self, "tasks"):
                crew_tasks = [
                    getattr(task, "description", "Unknown")[:50]
                    for task in crew_self.tasks or []
                ]
            
            # Start root span for crew execution
            trace_id = adapter.tracer.start_trace(
                name=f"Crew: {len(crew_agents)} agents, {len(crew_tasks)} tasks",
                metadata={
                    "framework": "crewai",
                    "agents": crew_agents,
                    "tasks": crew_tasks,
                },
            )
            
            try:
                # Execute crew
                result = original_kickoff(crew_self, *args, **kwargs)
                
                # End trace
                adapter.tracer.end_trace()
                
                return result
                
            except Exception as e:
                adapter.tracer.end_trace()
                raise
        
        Crew.kickoff = traced_kickoff
