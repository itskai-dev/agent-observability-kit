"""
CrewAI integration example.

Demonstrates automatic observability for CrewAI tasks and crews.

Requirements:
    pip install crewai
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent_observability import init_tracer

# Initialize tracer (auto-detects CrewAI)
tracer = init_tracer(agent_id="crewai-example")

print("🔍 Installed frameworks:", tracer.get_installed_frameworks())
print()

# Now use CrewAI normally - it's automatically traced!
try:
    from crewai import Agent, Task, Crew
    
    # Define agents
    researcher = Agent(
        role="Research Specialist",
        goal="Find accurate information about AI observability",
        backstory="You are an expert researcher with deep knowledge of AI systems.",
        verbose=True,
    )
    
    writer = Agent(
        role="Technical Writer",
        goal="Write clear, concise documentation",
        backstory="You excel at explaining complex technical concepts simply.",
        verbose=True,
    )
    
    # Define tasks
    research_task = Task(
        description="Research the benefits of AI agent observability",
        agent=researcher,
        expected_output="A list of 3-5 key benefits",
    )
    
    writing_task = Task(
        description="Write a short blog post based on the research findings",
        agent=writer,
        expected_output="A 200-word blog post",
    )
    
    # Create crew
    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, writing_task],
        verbose=True,
    )
    
    print("🚀 Running CrewAI crew...")
    print("   (All execution is automatically traced!)")
    print()
    
    # Execute crew - automatically traced!
    result = crew.kickoff()
    
    print("\n✅ Crew execution complete!")
    print(f"Result: {result}")
    
    print("\n📊 View trace:")
    print("   python server/app.py")
    print("   then open http://localhost:5000")
    
except ImportError:
    print("❌ CrewAI not installed!")
    print("   Install with: pip install crewai")
    print()
    print("   For this example, we'll simulate CrewAI traces using decorators...")
    
    from agent_observability import observe
    from agent_observability.span import SpanType
    
    @observe(span_type=SpanType.WORKFLOW_STEP)
    def research_task():
        return "Benefits: 1) Debug faster, 2) Track costs, 3) Monitor quality"
    
    @observe(span_type=SpanType.WORKFLOW_STEP)
    def writing_task(research_findings):
        return f"Blog post based on: {research_findings}"
    
    print("🚀 Running simulated crew...")
    
    research = research_task()
    blog_post = writing_task(research)
    
    print(f"\n✅ Complete! Result: {blog_post}")
    print("\n📊 View trace at http://localhost:5000")
