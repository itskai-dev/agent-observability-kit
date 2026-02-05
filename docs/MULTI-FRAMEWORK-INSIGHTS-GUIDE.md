# Multi-Framework Insights Guide

**Phase 2 Feature:** Framework-aware observability dashboard

---

## Overview

The Multi-Framework Insights dashboard provides visibility into how different agent frameworks (LangChain, CrewAI, AutoGen) are performing in your system. This is critical for:

- **Identifying bottlenecks** across frameworks
- **Optimizing costs** by framework
- **Understanding coordination patterns** in multi-framework systems
- **Making informed framework choices** based on real performance data

---

## Dashboard Components

### 1. Framework Distribution

Shows the percentage of traces using each framework.

**Use cases:**
- **Identify dominant frameworks** - Which framework handles most of your workload?
- **Track adoption trends** - Is your team migrating from one framework to another?
- **Validate architecture** - Does the distribution match your expectations?

**Example insights:**
- "80% of our traces are LangChain → Should we optimize LangChain chains first?"
- "CrewAI usage is growing 20% month-over-month → Time to invest in CrewAI expertise"

### 2. Performance by Framework

Displays average latency and success rate for each framework.

**Metrics:**
- **Average Duration** - Mean execution time across all spans
- **Success Rate** - % of traces without errors

**Use cases:**
- **Identify slow frameworks** - Which framework is the bottleneck?
- **Track reliability** - Which framework has the highest error rate?
- **Compare apples-to-apples** - Normalize performance across frameworks

**Example insights:**
- "AutoGen average latency is 2x higher than LangChain → Investigate multi-agent coordination overhead"
- "CrewAI success rate is 95% vs LangChain 99% → Check crew task definitions"

### 3. Active Adapters

Real-time status of detected framework adapters.

**Indicators:**
- 🟢 **Active** - Adapter installed and capturing traces
- 🔴 **Inactive** - Framework detected but adapter not running
- ⚪ **Not Detected** - Framework not found in environment

**Use cases:**
- **Verify setup** - Confirm auto-detection worked
- **Troubleshoot missing traces** - Is the adapter active?
- **Monitor adapter health** - Are adapters working as expected?

---

## Framework Filters

### Using Filters

Click a framework badge in the filter bar to show only traces from that framework:

- **All Traces** - Show everything (default)
- **🟦 LangChain** - LangChain-only traces
- **🟩 CrewAI** - CrewAI-only traces
- **🟧 AutoGen** - AutoGen-only traces
- **🟣 Multi-Framework** - Traces using multiple frameworks

### Use Cases

**1. Debugging Framework-Specific Issues**

Filter to a single framework to isolate problems:

```
Problem: "LangChain chains are slow"
Action: Filter to 🟦 LangChain → Sort by duration → Identify slowest chains
```

**2. Comparing Framework Performance**

Switch between filters to compare:

```
Question: "Should we use LangChain or CrewAI for task X?"
Action: 
  1. Filter to 🟦 LangChain → Note avg duration
  2. Filter to 🟩 CrewAI → Note avg duration
  3. Compare
```

**3. Tracking Multi-Framework Coordination**

Filter to **Multi-Framework** to see cross-framework traces:

```
Use case: "How do LangChain + CrewAI interact?"
Action: Filter to 🟣 Multi-Framework → Inspect handoff patterns
```

---

## Framework Badges

Each trace is tagged with color-coded framework badges:

- 🟦 **LangChain** - Blue
- 🟩 **CrewAI** - Green
- 🟧 **AutoGen** - Orange
- 🟣 **Multi-Framework** - Purple

### Visual Cues

Badges appear in:
- **Trace list** - Quick framework identification
- **Trace timeline** - Framework-specific spans color-coded
- **Span details** - Framework context in detail panels

---

## Framework-Specific Detail Panels

When viewing a trace, framework-specific context is shown:

### LangChain Traces

- **Chain type** - Sequential, Router, MapReduce, etc.
- **Callback events** - on_chain_start, on_llm_start, etc.
- **Tool invocations** - Which tools were called
- **Retrieval details** - Vector DB queries, documents retrieved

### CrewAI Traces

- **Crew name** - Which crew executed
- **Agent roles** - Agents involved (Billing Specialist, Refund Processor, etc.)
- **Task delegation** - Handoffs between agents
- **Collaboration patterns** - Sequential vs parallel execution

### AutoGen Traces

- **Conversation flow** - Message sequence between agents
- **Speaker selection** - GroupChat speaker logic
- **Termination reason** - Why conversation ended
- **Agent roles** - AssistantAgent, UserProxyAgent, etc.

### Multi-Framework Traces

- **Framework coordination** - Handoff points between frameworks
- **Data transformations** - How data flows between frameworks
- **Performance breakdown** - Time spent per framework

---

## Real-World Examples

### Example 1: Identifying Cross-Framework Bottlenecks

**Scenario:** Customer support system using LangChain → CrewAI → AutoGen

**Dashboard shows:**
- Framework Distribution: 30% LangChain, 40% CrewAI, 30% AutoGen
- Performance: LangChain 45ms, CrewAI 230ms, AutoGen 180ms

**Insight:** CrewAI is 5x slower than LangChain → Investigate crew task execution

**Action:** Filter to 🟩 CrewAI → Find slowest traces → Optimize agent prompts

**Result:** CrewAI latency reduced from 230ms to 150ms (35% improvement)

### Example 2: Cost Optimization

**Scenario:** Multi-framework system with high LLM costs

**Dashboard shows:**
- Active Adapters: LangChain ✅, CrewAI ✅, AutoGen ✅
- Framework Distribution: 20% LangChain, 50% CrewAI, 30% AutoGen

**Insight:** 50% of traces use CrewAI → Most cost-sensitive framework

**Action:** 
1. Filter to 🟩 CrewAI
2. Sort by cost (sum of LLM calls)
3. Identify expensive crews

**Result:** Found one crew making 12 LLM calls per task (redundant reasoning) → Reduced to 4 calls → 60% cost savings

### Example 3: Framework Migration

**Scenario:** Migrating from LangChain to CrewAI for task execution

**Dashboard tracking:**
- Week 1: 80% LangChain, 20% CrewAI
- Week 4: 50% LangChain, 50% CrewAI
- Week 8: 20% LangChain, 80% CrewAI

**Insight:** Migration progress visible in real-time

**Action:** Use performance metrics to validate CrewAI is performing as well or better

**Result:** Successful migration with data-driven confidence

---

## Advanced Use Cases

### 1. A/B Testing Frameworks

**Scenario:** Comparing LangChain vs CrewAI for the same task

**Setup:**
```python
# 50% traffic to LangChain
if random.random() < 0.5:
    result = langchain_chain.run(task)
else:
    result = crewai_crew.kickoff(task)
```

**Dashboard analysis:**
1. Run for 1 week
2. Filter to each framework
3. Compare:
   - Average latency
   - Success rate
   - Cost per execution

**Decision:** Choose framework based on data

### 2. Multi-Framework Optimization

**Scenario:** Pipeline using all three frameworks

**Pipeline:**
```
LangChain (RAG) → CrewAI (Task Execution) → AutoGen (Refinement)
```

**Dashboard insights:**
- LangChain: 45ms (10% of total time)
- CrewAI: 230ms (50% of total time)
- AutoGen: 180ms (40% of total time)

**Optimization strategy:**
1. Focus on CrewAI first (biggest impact)
2. Optimize AutoGen second
3. LangChain is fine (only 10% of time)

**Result:** 40% total latency reduction by focusing optimization efforts

### 3. Framework Health Monitoring

**Scenario:** Production system with multiple frameworks

**Dashboard monitoring:**
- Check **Active Adapters** daily
- Alert if adapter goes inactive
- Track success rate per framework
- Alert if any framework drops below 95% success rate

**Incident response:**
- Filter to failing framework
- Inspect error patterns
- Fix root cause

---

## API Integration

Access framework insights programmatically:

```python
from agent_observability.storage import FileStorage

storage = FileStorage()
traces = storage.list_traces(limit=1000)

# Framework distribution
framework_counts = {}
for trace in traces:
    fw = trace.get('framework', 'unknown')
    framework_counts[fw] = framework_counts.get(fw, 0) + 1

# Performance by framework
framework_perf = {}
for trace in traces:
    fw = trace.get('framework', 'unknown')
    if fw not in framework_perf:
        framework_perf[fw] = {'durations': [], 'errors': 0}
    
    framework_perf[fw]['durations'].append(trace['total_duration_ms'])
    if trace['status'] == 'error':
        framework_perf[fw]['errors'] += 1

# Calculate averages
for fw, data in framework_perf.items():
    avg_duration = sum(data['durations']) / len(data['durations'])
    error_rate = data['errors'] / len(data['durations'])
    print(f"{fw}: {avg_duration:.0f}ms avg, {error_rate:.1%} errors")
```

---

## Best Practices

### 1. Set Framework Explicitly

While auto-detection works, explicitly setting the framework improves accuracy:

```python
from agent_observability import init_tracer

tracer = init_tracer(agent_id="my-agent")
tracer.framework = "langchain"  # Explicit framework
```

### 2. Tag Multi-Framework Traces

When combining frameworks, set framework to "multi":

```python
with trace("hybrid_pipeline"):
    tracer.framework = "multi"
    langchain_result = langchain_chain.run(...)
    crew_result = crew.kickoff(...)
```

### 3. Monitor Framework Adoption

Track framework distribution over time:
- Export dashboard data weekly
- Plot framework % trends
- Adjust strategy based on adoption patterns

### 4. Use Filters During Debugging

Don't debug across all frameworks at once:
- Filter to single framework
- Isolate problem
- Fix root cause
- Then check other frameworks

---

## Troubleshooting

### Adapter Not Detected

**Symptom:** Active Adapters shows framework as inactive

**Causes:**
1. Framework not installed in environment
2. Auto-detection failed
3. Adapter import error

**Solutions:**
1. Check framework is installed: `pip list | grep <framework>`
2. Check adapter logs in console output
3. Manually initialize: `tracer.framework = "langchain"`

### Framework Not Tagged

**Symptom:** Trace shows framework = null or "unknown"

**Causes:**
1. Framework auto-detection failed
2. Using custom code without explicit tagging

**Solutions:**
1. Explicitly set framework: `tracer.framework = "langchain"`
2. For custom code, set to "custom": `tracer.framework = "custom"`

### Filters Not Working

**Symptom:** Clicking filter doesn't update trace list

**Causes:**
1. JavaScript error (check console)
2. Cached data

**Solutions:**
1. Hard refresh page (Cmd+Shift+R / Ctrl+Shift+R)
2. Clear browser cache
3. Restart server

---

## Future Enhancements

### Phase 3 (Planned)

- **Cross-framework metrics** - Track handoff latency between frameworks
- **Framework comparison view** - Side-by-side comparison of framework performance
- **Custom framework tags** - Support for custom framework names
- **Framework-specific alerts** - Set alerts per framework (e.g., "Alert if CrewAI success rate <95%")

### Phase 4 (Future)

- **Framework recommendations** - AI-powered suggestions ("Use CrewAI for this task")
- **Auto-optimization** - Automatically route tasks to best-performing framework
- **Framework versioning** - Track which framework version each trace used

---

## Feedback

Have ideas for improving multi-framework insights?

- Open a GitHub issue
- Join our Discord
- Submit a PR

We're building this with the community, for the community!

---

*Built with ❤️ by the OpenClaw team. MIT License.*
