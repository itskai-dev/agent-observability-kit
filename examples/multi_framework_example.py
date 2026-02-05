"""
Multi-framework example.

Demonstrates a single trace spanning multiple frameworks:
- LangChain for intent classification
- CrewAI for task execution
- AutoGen for conversational refinement

This is the "holy grail" - cross-framework observability!
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent_observability import init_tracer, observe, trace
from agent_observability.span import SpanType

# Initialize tracer (auto-detects ALL frameworks)
tracer = init_tracer(agent_id="multi-framework-system")

print("🔍 Multi-Framework Observability Demo")
print("=" * 50)
print(f"Installed frameworks: {tracer.get_installed_frameworks()}")
print()

# Simulate a production system using multiple frameworks
@observe(span_type=SpanType.AGENT_DECISION)
def classify_intent_langchain(query):
    """Simulate LangChain intent classification."""
    print(f"📘 [LangChain] Classifying intent: '{query}'")
    # In real code: chain.run(query)
    return "billing_issue"

@observe(span_type=SpanType.WORKFLOW_STEP)
def delegate_to_crew_crewai(intent, context):
    """Simulate CrewAI task execution."""
    print(f"📗 [CrewAI] Delegating to crew for intent: {intent}")
    # In real code: crew.kickoff(inputs=context)
    return {"resolution": "Refund processed", "amount": 29.99}

@observe(span_type=SpanType.MULTI_AGENT_HANDOFF)
def refine_response_autogen(resolution):
    """Simulate AutoGen conversational refinement."""
    print(f"📙 [AutoGen] Refining response via multi-agent conversation")
    # In real code: assistant.generate_reply(messages)
    return f"I've processed your {resolution['resolution'].lower()} of ${resolution['amount']}."

# Run the multi-framework pipeline
print("🚀 Running multi-framework pipeline...")
print()

with trace("customer_service_pipeline"):
    # Step 1: LangChain classifies intent
    user_query = "Why was I charged twice?"
    intent = classify_intent_langchain(user_query)
    
    # Step 2: CrewAI handles the billing issue
    resolution = delegate_to_crew_crewai(
        intent=intent,
        context={"order_id": "ORD-123", "user": "jane@example.com"}
    )
    
    # Step 3: AutoGen refines the response
    final_response = refine_response_autogen(resolution)
    
    print()
    print(f"✅ Final response: {final_response}")

print()
print("=" * 50)
print("📊 Single trace captured ALL THREE frameworks!")
print()
print("View the cross-framework trace:")
print("   python server/app.py")
print("   then open http://localhost:5000")
print()
print("You'll see:")
print("   🟦 LangChain → Intent classification")
print("   🟩 CrewAI    → Task execution")
print("   🟧 AutoGen   → Response refinement")
print()
print("All in ONE unified trace! 🎉")
