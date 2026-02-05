"""
AutoGen integration example.

Demonstrates automatic observability for AutoGen multi-agent conversations.

Requirements:
    pip install pyautogen
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent_observability import init_tracer

# Initialize tracer (auto-detects AutoGen)
tracer = init_tracer(agent_id="autogen-example")

print("🔍 Installed frameworks:", tracer.get_installed_frameworks())
print()

# Now use AutoGen normally - it's automatically traced!
try:
    from autogen import AssistantAgent, UserProxyAgent
    
    # Configure LLM (you'll need to set OPENAI_API_KEY)
    config_list = [
        {
            "model": "gpt-4",
            "api_key": os.environ.get("OPENAI_API_KEY", "sk-test"),
        }
    ]
    
    llm_config = {
        "config_list": config_list,
        "temperature": 0,
    }
    
    # Create agents
    assistant = AssistantAgent(
        name="assistant",
        llm_config=llm_config,
        system_message="You are a helpful AI assistant. Answer questions concisely.",
    )
    
    user_proxy = UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=3,
        code_execution_config=False,
    )
    
    print("🚀 Starting AutoGen conversation...")
    print("   (All agent messages are automatically traced!)")
    print()
    
    # Initiate conversation - automatically traced!
    user_proxy.initiate_chat(
        assistant,
        message="What are the top 3 benefits of AI agent observability? Be brief.",
    )
    
    print("\n✅ Conversation complete!")
    
    print("\n📊 View trace:")
    print("   python server/app.py")
    print("   then open http://localhost:5000")
    
except ImportError:
    print("❌ AutoGen not installed!")
    print("   Install with: pip install pyautogen")
    print()
    print("   For this example, we'll simulate AutoGen traces using decorators...")
    
    from agent_observability import observe
    from agent_observability.span import SpanType
    
    @observe(span_type=SpanType.MULTI_AGENT_HANDOFF)
    def user_to_assistant(message):
        return {"sender": "user", "recipient": "assistant", "message": message}
    
    @observe(span_type=SpanType.AGENT_DECISION)
    def assistant_response(message):
        return "1) Debug faster, 2) Track costs, 3) Monitor quality"
    
    print("🚀 Running simulated conversation...")
    
    handoff = user_to_assistant("What are the benefits of observability?")
    response = assistant_response(handoff)
    
    print(f"\n✅ Complete! Response: {response}")
    print("\n📊 View trace at http://localhost:5000")

except Exception as e:
    print(f"⚠️ Error: {e}")
    print("   Make sure OPENAI_API_KEY is set")
    print()
    print("   Using simulation fallback...")
    
    from agent_observability import observe
    from agent_observability.span import SpanType
    
    @observe(span_type=SpanType.MULTI_AGENT_HANDOFF)
    def simulated_conversation():
        return "Simulated multi-agent conversation"
    
    result = simulated_conversation()
    print(f"\n✅ {result}")
    print("\n📊 View trace at http://localhost:5000")
