# CrewAI Discord Announcement

**Channel:** #showcase or #general

---

Hey CrewAI community! 👋

Just shipped **Agent Observability Kit** - an open-source toolkit that gives you **deep visibility into CrewAI crews** (and other frameworks too).

## The Problem

CrewAI is amazing for orchestrating multi-agent workflows, but debugging production issues is hard:
- Limited visibility into agent decisions
- Can't track which agent is the bottleneck
- No unified view when combining CrewAI with other tools (LangChain, AutoGen, etc.)

## The Solution

**Agent Observability Kit** auto-detects CrewAI and captures:
- ✅ Every agent execution
- ✅ Task delegations & handoffs
- ✅ LLM calls with tokens & cost
- ✅ Tool invocations
- ✅ Cross-framework interactions

**Install:**
```bash
pip install agent-observability
python -m agent_observability.server
```

## What You See

Running a CrewAI crew? You get a visual timeline:

```
🟩 CrewAI Task: "Process refund"
   ├─ Agent: Billing Specialist (120ms)
   │  └─ 🤖 claude-3.5-sonnet (115ms, $0.0089)
   │     ├─ Prompt: "Analyze refund request..."
   │     └─ Response: "Approved - $29.99"
   ├─ Agent: Refund Processor (110ms)
   │  └─ 🛠️ Tool: process_refund (105ms)
   │     └─ Result: {"status": "success"}
   └─ Agent: Customer Notifier (45ms)
      └─ 🤖 gpt-4 (40ms, $0.0012)

✅ Total: 275ms | Cost: $0.0101
```

**Every agent. Every decision. One dashboard.**

## Multi-Framework Support

The killer feature? If you're combining CrewAI with other frameworks (LangChain for RAG, AutoGen for refinement), **you see them all in one trace**.

Example:
```python
from agent_observability import trace

with trace("customer_support"):
    # LangChain: Classify intent
    intent = langchain_chain.run(message)
    
    # CrewAI: Execute with crew
    result = crew.kickoff(intent)
    
    # See both in one timeline!
```

## Features (Phase 2 - Just Shipped!)

- 🟩 **CrewAI badges** - Color-coded in timeline
- 📊 **Framework insights** - Performance metrics per framework
- 🔍 **Adapter status** - See what's detected
- 📈 **Cost tracking** - LLM usage across all agents

## Real-World Results

> "We had a CrewAI crew that was mysteriously slow. The toolkit showed us one agent was being called in a loop. Fixed it, saved 60% in latency and costs."

## Try It

```bash
# Install
pip install agent-observability

# Run CrewAI example
git clone https://github.com/openclaw/agent-observability-kit
cd agent-observability-kit/examples
python crewai_example.py

# Start dashboard
python -m agent_observability.server
# Open http://localhost:5001
```

## Open Source

- **License:** MIT
- **GitHub:** https://github.com/openclaw/agent-observability-kit
- **Self-hosted:** Your data stays local
- **Free forever:** No pricing tiers

## Feedback Welcome!

This is v0.1.0 - **your feedback shapes the roadmap.**

What would make this more useful for CrewAI users?
- Better agent delegation tracking?
- Crew performance comparisons?
- Custom metrics for business logic?

Let me know! 🚀

---

*Built with ❤️ by OpenClaw team. Check it out and let us know what you think!*
