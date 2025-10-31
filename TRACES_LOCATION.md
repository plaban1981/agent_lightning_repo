# Where Traces Are Collected in Agent Lightning

## Quick Answer

**Traces are collected in the Agent Lightning Store** and optionally exported to external observability platforms.

## Primary Storage: Agent Lightning Store

### 1. InMemoryLightningStore (Development/Testing)

```python
import agentlightning as agl

# Create in-memory store
store = agl.InMemoryLightningStore()

# Create runner with store
runner = agl.LitAgentRunner(store=store)

# Execute agent - traces automatically collected
result = runner.step(
    agent=comprehension_qa_agent,
    task=task,
    resources={"prompt_template": prompt}
)

# ACCESS TRACES
rollouts = store.query_rollouts()
spans = store.query_spans()

print(f"Total rollouts: {len(rollouts)}")
print(f"Total spans: {len(spans)}")
```

**Location**: RAM (temporary)
**Persistence**: Lost when process ends
**Use Case**: Development, testing, debugging
**Access**: `store.query_rollouts()`, `store.query_spans()`

### 2. DistributedStore (Production)

```bash
# Terminal 1: Start central store server
$ agl store --port 4747

# Terminal 2-N: Run training with multiple runners
$ python train.py  # Connects to store at localhost:4747
```

```python
# In your code
trainer = agl.Trainer(
    algorithm=agl.APO(openai_client),
    store_host="localhost",
    store_port=4747,
    n_runners=8  # All runners send traces to central store
)
```

**Location**: Centralized service (localhost:4747)
**Persistence**: Durable (Redis, PostgreSQL, etc.)
**Use Case**: Production training with multiple runners
**Access**: Network API, same query methods

## Trace Data Structure

### What's Stored in Each Rollout

```json
{
  "rollout_id": "rollout_12345",
  "trace_id": "0x901befd2b714733033290802ecc2ea16",
  "task_id": "task_001",
  "question": "What is Agent Lightning?",
  "question_type": "factual",
  "answer": "Agent Lightning is a training framework...",
  "reward": 0.95,
  "duration_ms": 1234,
  "spans": [
    {
      "span_id": "0x344ccdf676f99c56",
      "name": "qa_agent_rollout",
      "kind": "rollout",
      "attributes": {
        "task_id": "task_001",
        "question": "What is Agent Lightning?",
        "final_reward": 0.95
      }
    },
    {
      "span_id": "0x81e4e860679c18c8",
      "name": "search_content",
      "kind": "tool",
      "attributes": {
        "query": "Agent Lightning",
        "results_count": 3
      }
    },
    {
      "span_id": "0x4c58e1c9b32dd967",
      "name": "llm_call",
      "kind": "llm",
      "attributes": {
        "model": "gpt-4",
        "temperature": 0.7,
        "answer": "Agent Lightning is a framework...",
        "total_tokens": 456
      }
    },
    {
      "span_id": "0xb2487bf6734a976d",
      "name": "calculate_reward",
      "kind": "reward",
      "attributes": {
        "relevance_reward": 0.4,
        "grounding_reward": 0.3,
        "similarity_reward": 0.25,
        "total_reward": 0.95
      }
    }
  ]
}
```

## Accessing Traces

### Basic Access

```python
# Get all rollouts
rollouts = store.query_rollouts()

for rollout in rollouts:
    print(f"Rollout {rollout.rollout_id}:")
    print(f"  Question: {rollout.question}")
    print(f"  Reward: {rollout.reward:.3f}")
    print(f"  Duration: {rollout.duration_ms}ms")
    print(f"  Spans: {len(rollout.spans)}")
```

### Filtered Queries

```python
# Get high-reward rollouts only
good_rollouts = store.query_rollouts(filter={"min_reward": 0.8})

# Get rollouts for specific task
task_rollouts = store.query_rollouts(filter={"task_id": "task_001"})

# Get all LLM call spans
llm_spans = store.query_spans(filter={"kind": "llm_call"})

# Get spans for specific rollout
rollout_spans = store.query_spans(filter={"rollout_id": "rollout_12345"})
```

### Analyzing Traces

```python
# Performance analysis
rewards = [r.reward for r in rollouts]
print(f"Average Reward: {sum(rewards) / len(rewards):.3f}")
print(f"Best Reward: {max(rewards):.3f}")

# Cost analysis
llm_spans = store.query_spans(filter={"kind": "llm_call"})
total_tokens = sum(span.attributes.get("total_tokens", 0) for span in llm_spans)
print(f"Total Tokens: {total_tokens:,}")

# Timing analysis
durations = [r.duration_ms for r in rollouts]
avg_duration = sum(durations) / len(durations)
print(f"Average Duration: {avg_duration:.0f}ms")

# Find best prompt
best_rollout = max(rollouts, key=lambda r: r.reward)
print(f"Best Prompt: {best_rollout.spans[0].attributes.get('prompt_template')}")
```

## Secondary Storage: OpenTelemetry Exporters

### 1. Console Export (Debugging)

```python
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)

# Traces printed to stdout as JSON
```

**Location**: stdout/stderr
**Use Case**: Quick debugging during development

### 2. Jaeger Export (Distributed Tracing UI)

```bash
# Install exporter
pip install opentelemetry-exporter-jaeger

# Start Jaeger (Docker)
docker run -d --name jaeger \
  -p 16686:16686 \
  -p 6831:6831/udp \
  jaegertracing/all-in-one:latest
```

```python
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor

jaeger_exporter = JaegerExporter(
    agent_host_name="localhost",
    agent_port=6831,
)

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
trace.set_tracer_provider(provider)
```

**View at**: http://localhost:16686
**Features**: Visual trace timeline, span relationships, filtering

### 3. File Export (Persistent Logs)

```python
import json
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

class FileSpanExporter(SpanExporter):
    def __init__(self, file_path: str):
        self.file_path = file_path

    def export(self, spans):
        with open(self.file_path, 'a') as f:
            for span in spans:
                span_data = {
                    'name': span.name,
                    'trace_id': format(span.context.trace_id, '032x'),
                    'span_id': format(span.context.span_id, '016x'),
                    'start_time': span.start_time,
                    'end_time': span.end_time,
                    'attributes': dict(span.attributes),
                }
                f.write(json.dumps(span_data) + '\n')
        return SpanExportResult.SUCCESS

exporter = FileSpanExporter('./traces/rollouts.jsonl')
provider.add_span_processor(BatchSpanProcessor(exporter))
```

**Location**: `./traces/rollouts.jsonl`
**Use Case**: Persistent logs for later analysis

## Real-Time Observability with Hooks

```python
class TraceHook(agl.Hook):
    def on_trace_start(self, trace):
        print(f"[TRACE START] {trace.name}")

    def on_trace_end(self, trace):
        print(f"[TRACE END] {trace.name} - Duration: {trace.duration}ms")

    def on_rollout_start(self, rollout):
        print(f"[ROLLOUT START] Task: {rollout.task_id}")

    def on_rollout_end(self, rollout):
        print(f"[ROLLOUT END] Reward: {rollout.reward:.3f}")

# Use hook
hook = TraceHook()
trainer = agl.Trainer(
    algorithm=agl.APO(openai_client),
    hooks=[hook]
)
```

**Location**: Real-time callbacks during execution
**Use Case**: Live monitoring and debugging

## Trace Collection Flow

```
┌─────────────────────────────────────────────────────────┐
│                  Agent Execution                        │
│  @agl.rollout decorated function                       │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│              OpenTelemetry SDK                          │
│  - Creates spans with trace_id, span_id                │
│  - Adds timestamps and attributes                       │
│  - Builds parent-child relationships                    │
└────────────────┬────────────────────────────────────────┘
                 │
                 ├─────────────────┬─────────────────┬─────
                 ▼                 ▼                 ▼
┌──────────────────────┐  ┌──────────────┐  ┌─────────────┐
│ Agent Lightning      │  │  Jaeger      │  │   File      │
│      Store           │  │  Exporter    │  │  Exporter   │
│                      │  │              │  │             │
│ query_rollouts()     │  │ localhost:   │  │ ./traces/   │
│ query_spans()        │  │   16686      │  │ *.jsonl     │
└──────────────────────┘  └──────────────┘  └─────────────┘
```

## What Traces Contain

### Rollout-Level Data
- Task ID, question, question type
- Final answer generated
- Total reward score
- Execution duration
- All child spans

### Span-Level Data
- Operation name (search_content, llm_call, etc.)
- Span type/kind (tool, llm, reward)
- Timing (start, end, duration)
- Attributes (operation-specific data)
- Parent-child relationships
- Status (ok, error)

### Specific Span Types

#### Tool Spans
```json
{
  "name": "search_content",
  "kind": "tool",
  "attributes": {
    "query": "search query",
    "results_count": 3,
    "top_k": 3
  }
}
```

#### LLM Spans
```json
{
  "name": "llm_call",
  "kind": "llm",
  "attributes": {
    "model": "gpt-4",
    "temperature": 0.7,
    "max_tokens": 500,
    "prompt": "...",
    "response": "...",
    "total_tokens": 456,
    "prompt_tokens": 123,
    "completion_tokens": 333
  }
}
```

#### Reward Spans
```json
{
  "name": "calculate_reward",
  "kind": "reward",
  "attributes": {
    "relevance_reward": 0.4,
    "grounding_reward": 0.3,
    "similarity_reward": 0.25,
    "total_reward": 0.95
  }
}
```

## Debugging with Traces

### Isolated Runner Testing

```python
from comprehension_qa_agent import QAAgentDebugger

# Test agent with isolated runner
results = QAAgentDebugger.test_with_runner(
    task=task,
    prompt_template=prompt
)

# Inspect traces
print(f"Rollouts: {len(results['rollouts'])}")
print(f"Spans: {len(results['spans'])}")

# Examine specific rollout
rollout = results['rollouts'][0]
print(f"Reward: {rollout.reward:.3f}")
for span in rollout.spans:
    print(f"  - {span.name}: {span.duration_ms}ms")
```

## Production Setup

```python
# Distributed training with central trace collection

# Configuration
config = MasterConfig()
config.environment.store_type = "distributed"
config.environment.store_host = "trace-server.example.com"
config.environment.store_port = 4747

# Trainer automatically connects to distributed store
trainer = agl.Trainer(
    algorithm=agl.APO(openai_client),
    n_runners=16,
    store_host=config.environment.store_host,
    store_port=config.environment.store_port
)

# All 16 runners send traces to central store
trainer.fit(train_dataset, val_dataset)

# Access traces from anywhere
traces = trainer.store.query_rollouts()
```

## Summary

### Where Are Traces?

1. **Primary**: Agent Lightning Store
   - `InMemoryLightningStore` (development)
   - `DistributedStore` (production)
   - Access: `store.query_rollouts()`, `store.query_spans()`

2. **Secondary**: OpenTelemetry Exporters
   - Console (stdout)
   - Jaeger (http://localhost:16686)
   - Files (./traces/*.jsonl)
   - Cloud platforms (DataDog, Honeycomb, etc.)

3. **Real-Time**: Hooks
   - Live callbacks during execution
   - For monitoring and debugging

### What's Collected?

- ✓ Complete rollout records (task → answer → reward)
- ✓ Individual span traces (tools, LLM, rewards)
- ✓ Timing information (duration, timestamps)
- ✓ Operation attributes (inputs, outputs, metadata)
- ✓ Parent-child relationships (trace hierarchy)
- ✓ Error information (status, messages)

### How to Access?

```python
# After training
rollouts = store.query_rollouts()
spans = store.query_spans()

# Analyze performance
best_rollout = max(rollouts, key=lambda r: r.reward)
print(f"Best reward: {best_rollout.reward}")

# Analyze costs
llm_spans = store.query_spans(filter={"kind": "llm_call"})
total_cost = sum(span.attributes.get("total_tokens", 0) for span in llm_spans)
```

---

**See Also**:
- `traces_and_observability.py` - Full demonstration
- `test_implementation.py` - Working examples
- Agent Lightning Debugging Guide: https://microsoft.github.io/agent-lightning/latest/tutorials/debug/
