"""
Demo: Where to See Traces in LangChain + Groq Agent

This script shows you EXACTLY where traces appear and how to view them.
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()

# UTF-8 encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from langchain_groq_agent import (
    LangChainGroqQAAgent,
    ComprehensionTask,
    GroqConfig
)


print("=" * 80)
print("TRACE VIEWING DEMO")
print("=" * 80)

# Check if API key is available
has_groq_key = bool(os.getenv("GROQ_API_KEY"))

if not has_groq_key:
    print("\n⚠️  GROQ_API_KEY not found - Running in DEMO mode")
    print("\nTo see REAL traces with LLM calls:")
    print("1. Get free key: https://console.groq.com/")
    print("2. Add to .env: GROQ_API_KEY=your_key")
    print("3. Run this script again\n")

    print("Showing trace locations...\n")
else:
    print("\n✓ GROQ_API_KEY found - Will show REAL traces\n")

print("=" * 80)
print("WHERE TRACES APPEAR")
print("=" * 80)

print("""
When you run: python langchain_groq_agent.py

Traces appear in 3 places:

1. 📺 CONSOLE OUTPUT (stdout)
   ├─ Trace JSON printed to terminal
   ├─ Shows: span_id, trace_id, attributes
   └─ Location: Your terminal window

2. 💾 OPENTELEMETRY SPANS
   ├─ Collected by OpenTelemetry SDK
   ├─ Can be exported to various backends
   └─ Location: Memory or external service

3. 🔍 PROGRAMMATIC ACCESS
   ├─ Query traces via code
   ├─ Access span details, timing, attributes
   └─ Location: Your Python code

Let's see each one...
""")

# ============================================================================
# DEMO 1: Console Output Traces
# ============================================================================

print("\n" + "=" * 80)
print("DEMO 1: CONSOLE OUTPUT TRACES")
print("=" * 80)

print("""
When enable_tracing=True (default), traces print to console:
""")

if has_groq_key:
    print("\n🔄 Running agent with tracing enabled...\n")

    # Initialize agent WITH tracing
    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=True)

    # Create simple task
    task = ComprehensionTask(
        task_id="trace_demo_001",
        question="What is tracing?",
        context="Tracing tracks operations and their timing for observability.",
        question_type="factual"
    )

    print("=" * 80)
    print("WATCH THE TRACES APPEAR BELOW:")
    print("=" * 80)

    # Execute - traces will print automatically
    result = agent.answer_question(task, verbose=False)

    print("\n" + "=" * 80)
    print("TRACES PRINTED ABOVE ⬆️")
    print("=" * 80)

    print(f"""
You just saw JSON traces printed to console!

Each trace shows:
- name: Operation name (e.g., "qa_agent_rollout", "llm_call")
- trace_id: Unique ID linking related operations
- span_id: Unique ID for this specific operation
- attributes: Operation-specific data (question, answer, reward)
- start_time/end_time: Timing information

Result from this run:
- Answer: {result['answer'][:100]}...
- Reward: {result['reward']:.3f}
- Model: {result['model']}
    """)
else:
    print("""
Example trace output (when you have API key):

{
    "name": "qa_agent_rollout",
    "trace_id": "0x901befd2b714733033290802ecc2ea16",
    "span_id": "0x344ccdf676f99c56",
    "attributes": {
        "task_id": "trace_demo_001",
        "question": "What is tracing?",
        "answer": "Tracing tracks operations...",
        "reward": 0.95
    },
    "start_time": "2025-10-31T10:00:00Z",
    "end_time": "2025-10-31T10:00:01Z"
}

↑ This appears in your terminal automatically!
    """)

# ============================================================================
# DEMO 2: Accessing Traces Programmatically
# ============================================================================

print("\n" + "=" * 80)
print("DEMO 2: ACCESSING TRACES PROGRAMMATICALLY")
print("=" * 80)

print("""
You can access trace data directly in your code:
""")

print("""
```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter

# Setup tracing
provider = TracerProvider()
processor = SimpleSpanProcessor(ConsoleSpanExporter())
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

# Get tracer
tracer = trace.get_tracer(__name__)

# Your code with tracing
with tracer.start_as_current_span("my_operation") as span:
    span.set_attribute("key", "value")
    # ... your code ...
```

Traces appear automatically in console!
""")

# ============================================================================
# DEMO 3: Saving Traces to File
# ============================================================================

print("\n" + "=" * 80)
print("DEMO 3: SAVING TRACES TO FILE")
print("=" * 80)

print("""
To save traces to a file instead of console:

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
                    'attributes': dict(span.attributes),
                }
                f.write(json.dumps(span_data) + '\\n')
        return SpanExportResult.SUCCESS

# Use it
exporter = FileSpanExporter('./traces/my_traces.jsonl')
processor = SimpleSpanProcessor(exporter)
provider.add_span_processor(processor)
```

Traces saved to: ./traces/my_traces.jsonl
""")

# ============================================================================
# DEMO 4: Visual Trace Viewer (Jaeger)
# ============================================================================

print("\n" + "=" * 80)
print("DEMO 4: VISUAL TRACE VIEWER (JAEGER)")
print("=" * 80)

print("""
For visual trace exploration, use Jaeger:

Step 1: Install Jaeger exporter
```bash
pip install opentelemetry-exporter-jaeger
```

Step 2: Start Jaeger (Docker)
```bash
docker run -d --name jaeger \\
  -p 16686:16686 \\
  -p 6831:6831/udp \\
  jaegertracing/all-in-one:latest
```

Step 3: Configure in your code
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

Step 4: View traces
Open browser: http://localhost:16686

You'll see:
- Timeline view of all operations
- Span relationships (parent/child)
- Detailed attributes for each span
- Performance metrics
""")

# ============================================================================
# DEMO 5: Trace Locations Summary
# ============================================================================

print("\n" + "=" * 80)
print("TRACE LOCATIONS SUMMARY")
print("=" * 80)

print("""
When you run: python langchain_groq_agent.py

┌─────────────────────────────────────────────────────────────┐
│ Trace Output Location                                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ 1️⃣  CONSOLE (Default)                                       │
│    Location: Your terminal window                          │
│    Format: JSON traces printed to stdout                   │
│    When: Immediately as operations execute                 │
│                                                             │
│ 2️⃣  FILE (Optional)                                         │
│    Location: ./traces/rollouts.jsonl                       │
│    Format: One JSON object per line                        │
│    When: If FileSpanExporter configured                    │
│                                                             │
│ 3️⃣  JAEGER UI (Optional)                                    │
│    Location: http://localhost:16686                        │
│    Format: Visual timeline and span tree                   │
│    When: If Jaeger exporter configured                     │
│                                                             │
│ 4️⃣  MEMORY (Always)                                         │
│    Location: OpenTelemetry SDK in-memory                   │
│    Format: Span objects                                    │
│    When: During execution                                  │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Default behavior: Traces print to console (option 1)
""")

# ============================================================================
# PRACTICAL EXAMPLES
# ============================================================================

print("\n" + "=" * 80)
print("PRACTICAL EXAMPLES")
print("=" * 80)

print("""
Example 1: See traces in console (DEFAULT)
───────────────────────────────────────────
$ python langchain_groq_agent.py

→ Traces appear in your terminal automatically


Example 2: Save traces to file
───────────────────────────────
Modify langchain_groq_agent.py to add FileSpanExporter
→ Traces saved to ./traces/my_traces.jsonl


Example 3: View in Jaeger UI
─────────────────────────────
1. Start Jaeger: docker run -p 16686:16686 -p 6831:6831/udp jaegertracing/all-in-one
2. Add Jaeger exporter to code
3. Run: python langchain_groq_agent.py
4. Open: http://localhost:16686
→ Visual trace exploration


Example 4: Disable tracing
───────────────────────────
agent = LangChainGroqQAAgent(enable_tracing=False)
→ No traces printed (silent mode)
""")

# ============================================================================
# TRY IT NOW
# ============================================================================

print("\n" + "=" * 80)
print("🚀 TRY IT NOW")
print("=" * 80)

if has_groq_key:
    print("""
You have a Groq API key! Run this to see traces:

    python langchain_groq_agent.py

Watch your console - you'll see JSON traces appear like this:

    {
        "name": "qa_agent_rollout",
        "trace_id": "0x...",
        "attributes": {...},
        ...
    }

That's where the traces are! 👆
    """)
else:
    print("""
To see REAL traces:

Step 1: Get free Groq API key
    → https://console.groq.com/

Step 2: Add to .env file
    GROQ_API_KEY=your_key_here

Step 3: Run the agent
    python langchain_groq_agent.py

Step 4: Watch console output
    → Traces appear as JSON in terminal! 📺
    """)

print("\n" + "=" * 80)
print("QUICK REFERENCE")
print("=" * 80)

print("""
Command                          Where Traces Appear
──────────────────────────────────────────────────────────────
python langchain_groq_agent.py   → Console (stdout)
                                 → JSON format
                                 → Real-time

python traces_and_observability.py → Console demo
                                    → Shows trace structure

With Jaeger configured          → http://localhost:16686
                                → Visual UI
                                → Timeline view

With FileExporter configured    → ./traces/*.jsonl
                                → Persistent logs
                                → One line per span
""")

print("\n" + "=" * 80)
print("✅ DEMO COMPLETE")
print("=" * 80)

print("""
Now you know where to find traces!

Default location: 📺 CONSOLE OUTPUT (your terminal)

Just run: python langchain_groq_agent.py
And watch the JSON traces appear! ✨
""")

if not has_groq_key:
    print("💡 Add GROQ_API_KEY to .env to see real traces!")

print("=" * 80 + "\n")
