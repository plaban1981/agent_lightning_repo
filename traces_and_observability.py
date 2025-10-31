"""
Traces and Observability in Agent Lightning

This module explains and demonstrates where traces are collected,
how they're stored, and how to access them for debugging and analysis.
"""

import sys
import os

# Set UTF-8 encoding for Windows compatibility
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter, BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.trace import Status, StatusCode
import json
from typing import List, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime


# ============================================================================
# TRACE COLLECTION ARCHITECTURE
# ============================================================================

"""
Agent Lightning Trace Collection Flow:

┌─────────────────────────────────────────────────────────────────┐
│                         AGENT EXECUTION                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  @agl.rollout decorated function                               │
│  ├── Start Rollout Span                                        │
│  │   ├── Task ID, Question, Context                           │
│  │   └── Rollout metadata                                     │
│  │                                                             │
│  ├── Tool Execution Spans                                      │
│  │   ├── search_content span                                  │
│  │   │   └── query, results_count                            │
│  │   ├── extract_keywords span                                │
│  │   │   └── keywords_count                                   │
│  │   └── chunk_content span                                   │
│  │       └── chunks_count                                     │
│  │                                                             │
│  ├── LLM Call Span                                            │
│  │   ├── model, temperature, max_tokens                       │
│  │   ├── prompt (input)                                       │
│  │   ├── response (output)                                    │
│  │   └── token usage                                          │
│  │                                                             │
│  ├── Reward Calculation Span                                  │
│  │   ├── relevance_reward                                     │
│  │   ├── grounding_reward                                     │
│  │   ├── similarity_reward                                    │
│  │   └── total_reward                                         │
│  │                                                             │
│  └── End Rollout Span                                         │
│      └── final_reward, duration                               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OPENTELEMETRY SDK                            │
├─────────────────────────────────────────────────────────────────┤
│  - Collects all spans                                          │
│  - Adds timestamps, trace IDs, span IDs                       │
│  - Builds parent-child relationships                           │
│  - Processes through exporters                                 │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AGENT LIGHTNING STORE                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  InMemoryLightningStore (for development/testing)              │
│  ├── Rollouts: Complete execution records                     │
│  │   └── List[Rollout]                                        │
│  ├── Spans: Individual operation traces                       │
│  │   └── List[Span]                                           │
│  └── Query methods: Access collected data                     │
│                                                                 │
│  DistributedStore (for production)                            │
│  ├── Persistent storage (database, Redis, etc.)               │
│  ├── Distributed access across runners                        │
│  └── Scalable for large training runs                         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
"""


# ============================================================================
# TRACE STORAGE LOCATIONS
# ============================================================================

class TraceStorageLocations:
    """Where traces are stored in Agent Lightning."""

    @staticmethod
    def get_locations() -> Dict[str, str]:
        """Get all trace storage locations."""
        return {
            # 1. In-Memory Store (Development/Testing)
            "in_memory_store": """
                Location: RAM (temporary)
                Access: store.query_rollouts(), store.query_spans()
                Use Case: Development, testing, debugging
                Persistence: Lost when process ends
            """,

            # 2. File-Based Store (Local Development)
            "file_store": """
                Location: ./agent_lightning/data/traces/
                Format: JSON or binary format
                Access: File system or store API
                Use Case: Local experiments with persistence
                Persistence: Saved to disk
            """,

            # 3. Distributed Store (Production)
            "distributed_store": """
                Location: Centralized service (host:port)
                Backend: Redis, PostgreSQL, or custom
                Access: Network API (gRPC or REST)
                Use Case: Production training with multiple runners
                Persistence: Durable storage
            """,

            # 4. OpenTelemetry Exporters (External Systems)
            "otel_exporters": """
                Location: External observability platforms
                Examples:
                  - Jaeger (http://localhost:16686)
                  - Zipkin (http://localhost:9411)
                  - DataDog, Honeycomb, etc.
                Access: Platform-specific UI/API
                Use Case: Production monitoring and analysis
            """,

            # 5. Console/Logs (Debugging)
            "console_logs": """
                Location: stdout/stderr
                Format: Text logs
                Access: Terminal output or log files
                Use Case: Quick debugging and development
            """
        }


# ============================================================================
# SPAN DATA STRUCTURE
# ============================================================================

@dataclass
class SpanRecord:
    """Represents a single span (operation) in Agent Lightning."""

    # Identity
    span_id: str
    trace_id: str
    name: str  # e.g., "search_content", "llm_call", "calculate_reward"
    kind: str  # "rollout", "tool", "llm", "reward"

    # Timing
    start_time: str
    end_time: str
    duration_ms: float

    # Attributes (operation-specific data)
    attributes: Dict[str, Any]

    # Status
    status: str  # "ok", "error"

    # Optional fields
    parent_span_id: str = None
    status_message: str = ""
    events: List[Dict[str, Any]] = None


@dataclass
class RolloutRecord:
    """Represents a complete rollout (agent execution cycle)."""

    # Identity
    rollout_id: str
    trace_id: str

    # Task Information
    task_id: str
    question: str
    question_type: str

    # Results
    answer: str
    reward: float

    # Timing
    start_time: str
    end_time: str
    duration_ms: float

    # All spans in this rollout
    spans: List[SpanRecord]

    # Metadata
    model: str
    runner_id: int
    algorithm: str


# ============================================================================
# ACCESSING TRACES
# ============================================================================

class TraceAccessor:
    """Methods to access traces from Agent Lightning Store."""

    def __init__(self, store):
        """
        Initialize accessor with a store.

        Args:
            store: InMemoryLightningStore or DistributedStore instance
        """
        self.store = store

    def get_all_rollouts(self) -> List[RolloutRecord]:
        """Get all completed rollouts."""
        return self.store.query_rollouts()

    def get_rollouts_by_reward(self, min_reward: float = 0.0) -> List[RolloutRecord]:
        """Get rollouts filtered by minimum reward."""
        return self.store.query_rollouts(filter={"min_reward": min_reward})

    def get_rollouts_by_task(self, task_id: str) -> List[RolloutRecord]:
        """Get rollouts for a specific task."""
        return self.store.query_rollouts(filter={"task_id": task_id})

    def get_all_spans(self) -> List[SpanRecord]:
        """Get all recorded spans."""
        return self.store.query_spans()

    def get_spans_by_type(self, span_type: str) -> List[SpanRecord]:
        """Get spans of a specific type (e.g., 'llm_call', 'tool')."""
        return self.store.query_spans(filter={"kind": span_type})

    def get_spans_by_rollout(self, rollout_id: str) -> List[SpanRecord]:
        """Get all spans for a specific rollout."""
        return self.store.query_spans(filter={"rollout_id": rollout_id})

    def get_trace_tree(self, trace_id: str) -> Dict[str, Any]:
        """Build hierarchical tree of spans for a trace."""
        spans = self.store.query_spans(filter={"trace_id": trace_id})

        # Build tree structure
        tree = {}
        for span in spans:
            if span.parent_span_id is None:
                tree[span.span_id] = {
                    "span": span,
                    "children": []
                }

        # Add children
        for span in spans:
            if span.parent_span_id:
                if span.parent_span_id in tree:
                    tree[span.parent_span_id]["children"].append({
                        "span": span,
                        "children": []
                    })

        return tree


# ============================================================================
# PRACTICAL EXAMPLES
# ============================================================================

class TraceExamples:
    """Practical examples of working with traces."""

    @staticmethod
    def example_basic_trace_collection():
        """Basic example of trace collection."""
        print("=" * 80)
        print("EXAMPLE 1: Basic Trace Collection")
        print("=" * 80)

        # Setup OpenTelemetry
        resource = Resource.create({"service.name": "qa-agent"})
        provider = TracerProvider(resource=resource)

        # Use console exporter for debugging
        processor = SimpleSpanProcessor(ConsoleSpanExporter())
        provider.add_span_processor(processor)
        trace.set_tracer_provider(provider)

        tracer = trace.get_tracer(__name__)

        # Simulate agent execution with tracing
        with tracer.start_as_current_span("qa_agent_rollout") as rollout_span:
            rollout_span.set_attribute("task_id", "example_001")
            rollout_span.set_attribute("question", "What is Agent Lightning?")

            # Tool execution
            with tracer.start_as_current_span("search_content") as tool_span:
                tool_span.set_attribute("query", "Agent Lightning")
                tool_span.set_attribute("results_count", 3)

            # LLM call
            with tracer.start_as_current_span("llm_call") as llm_span:
                llm_span.set_attribute("model", "gpt-4")
                llm_span.set_attribute("temperature", 0.7)
                llm_span.set_attribute("answer", "Agent Lightning is a framework...")

            # Reward calculation
            with tracer.start_as_current_span("calculate_reward") as reward_span:
                reward_span.set_attribute("relevance_reward", 0.4)
                reward_span.set_attribute("grounding_reward", 0.3)
                reward_span.set_attribute("similarity_reward", 0.25)
                reward_span.set_attribute("total_reward", 0.95)

            rollout_span.set_attribute("final_reward", 0.95)
            rollout_span.set_status(Status(StatusCode.OK))

        print("\n✓ Traces collected and exported to console")

    @staticmethod
    def example_store_access():
        """Example of accessing traces from store."""
        print("\n" + "=" * 80)
        print("EXAMPLE 2: Accessing Traces from Store")
        print("=" * 80)

        print("""
# In your code:

import agentlightning as agl

# Create store
store = agl.InMemoryLightningStore()

# Create runner with store
runner = agl.LitAgentRunner(store=store)

# Execute agent
result = runner.step(
    agent=comprehension_qa_agent,
    task=task,
    resources={"prompt_template": prompt}
)

# Access traces
rollouts = store.query_rollouts()
print(f"Total rollouts: {len(rollouts)}")

for rollout in rollouts:
    print(f"Rollout {rollout.rollout_id}:")
    print(f"  Reward: {rollout.reward}")
    print(f"  Duration: {rollout.duration_ms}ms")
    print(f"  Spans: {len(rollout.spans)}")

# Access specific spans
llm_spans = store.query_spans(filter={"kind": "llm_call"})
for span in llm_spans:
    print(f"LLM Call: {span.attributes.get('model')}")
    print(f"  Duration: {span.duration_ms}ms")
        """)

        print("✓ Store access pattern demonstrated")

    @staticmethod
    def example_distributed_store():
        """Example of distributed store setup."""
        print("\n" + "=" * 80)
        print("EXAMPLE 3: Distributed Store Setup")
        print("=" * 80)

        print("""
# Terminal 1: Start the store server
$ agl store --port 4747

# Terminal 2: Run algorithm process
$ AGL_CURRENT_ROLE=algorithm python train.py

# Terminal 3: Run runner processes
$ AGL_CURRENT_ROLE=runner python train.py

# All processes connect to store at localhost:4747
# Traces are collected centrally and accessible to all

# In your code:
trainer = agl.Trainer(
    algorithm=agl.APO(openai_client),
    store_host="localhost",
    store_port=4747,
    n_runners=8
)

# Traces from all 8 runners are collected in central store
        """)

        print("✓ Distributed store setup shown")

    @staticmethod
    def example_trace_analysis():
        """Example of analyzing collected traces."""
        print("\n" + "=" * 80)
        print("EXAMPLE 4: Trace Analysis")
        print("=" * 80)

        print("""
# Analyze traces after training

# 1. Performance Analysis
rollouts = store.query_rollouts()
rewards = [r.reward for r in rollouts]
print(f"Average Reward: {sum(rewards) / len(rewards):.3f}")
print(f"Best Reward: {max(rewards):.3f}")
print(f"Worst Reward: {min(rewards):.3f}")

# 2. LLM Cost Analysis
llm_spans = store.query_spans(filter={"kind": "llm_call"})
total_tokens = sum(span.attributes.get("total_tokens", 0) for span in llm_spans)
print(f"Total Tokens Used: {total_tokens:,}")

# 3. Timing Analysis
durations = [r.duration_ms for r in rollouts]
print(f"Average Duration: {sum(durations) / len(durations):.0f}ms")

# 4. Error Analysis
errors = [r for r in rollouts if r.status != "ok"]
print(f"Failed Rollouts: {len(errors)} / {len(rollouts)}")

# 5. Best Prompt Analysis
best_rollout = max(rollouts, key=lambda r: r.reward)
best_prompt = best_rollout.spans[0].attributes.get("prompt_template")
print(f"Best Performing Prompt: {best_prompt}")
        """)

        print("✓ Trace analysis examples shown")


# ============================================================================
# TRACE EXPORT CONFIGURATIONS
# ============================================================================

class TraceExportConfig:
    """Configuration for exporting traces to different backends."""

    @staticmethod
    def configure_jaeger_export():
        """Configure export to Jaeger (distributed tracing system)."""
        print("\n" + "=" * 80)
        print("EXPORTING TO JAEGER")
        print("=" * 80)

        print("""
# Install Jaeger exporter
pip install opentelemetry-exporter-jaeger

# In your code:
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# Configure exporter
jaeger_exporter = JaegerExporter(
    agent_host_name="localhost",
    agent_port=6831,
)

# Add to provider
provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
trace.set_tracer_provider(provider)

# View traces at: http://localhost:16686
        """)

    @staticmethod
    def configure_file_export():
        """Configure export to JSON files."""
        print("\n" + "=" * 80)
        print("EXPORTING TO FILES")
        print("=" * 80)

        print("""
# Custom file exporter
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
                f.write(json.dumps(span_data) + '\\n')
        return SpanExportResult.SUCCESS

# Use it
exporter = FileSpanExporter('./traces/rollouts.jsonl')
provider.add_span_processor(BatchSpanProcessor(exporter))

# Traces saved to: ./traces/rollouts.jsonl
        """)


# ============================================================================
# MAIN DEMONSTRATION
# ============================================================================

if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "TRACES AND OBSERVABILITY IN AGENT LIGHTNING" + " " * 15 + "║")
    print("╚" + "=" * 78 + "╝")

    # Show where traces are stored
    print("\n" + "=" * 80)
    print("TRACE STORAGE LOCATIONS")
    print("=" * 80)

    locations = TraceStorageLocations.get_locations()
    for i, (name, description) in enumerate(locations.items(), 1):
        print(f"\n{i}. {name.replace('_', ' ').title()}:")
        print(description)

    # Run examples
    TraceExamples.example_basic_trace_collection()
    TraceExamples.example_store_access()
    TraceExamples.example_distributed_store()
    TraceExamples.example_trace_analysis()

    # Export configurations
    TraceExportConfig.configure_jaeger_export()
    TraceExportConfig.configure_file_export()

    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY: WHERE TRACES ARE COLLECTED")
    print("=" * 80)
    print("""
Traces are collected in multiple locations depending on your setup:

1. PRIMARY LOCATION: Agent Lightning Store
   - InMemoryLightningStore (development)
   - DistributedStore (production)
   - Access via: store.query_rollouts(), store.query_spans()

2. SECONDARY LOCATION: OpenTelemetry Exporters
   - Console (stdout/stderr)
   - Jaeger (http://localhost:16686)
   - File system (./traces/*.jsonl)
   - Cloud platforms (DataDog, Honeycomb, etc.)

3. ACCESS PATTERNS:
   - During training: Use hooks to observe real-time
   - After training: Query store for analysis
   - Production: Export to observability platform

4. KEY DATA COLLECTED:
   - Rollout metadata (task, reward, duration)
   - Span details (operation type, timing, attributes)
   - LLM calls (prompts, responses, tokens)
   - Tool executions (inputs, outputs)
   - Reward breakdowns (components, total)
   - Error information (status, messages)

NEXT STEPS:
1. Run test with tracing: python test_implementation.py
2. Access traces via store API
3. Configure exporters for your needs
4. Analyze traces for optimization insights
    """)

    print("=" * 80)
    print("Trace collection guide complete!")
    print("=" * 80)
