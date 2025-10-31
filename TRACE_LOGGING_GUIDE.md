# 📊 JSON Trace Logging Guide

## 🎯 Overview

Generate and analyze JSON trace logs for every Q&A interaction!

**Files Created:**
- ✅ `interactive_qa_with_logs.py` - Q&A agent with JSON logging
- ✅ `view_trace_logs.py` - Trace log viewer and analyzer

## 🚀 Quick Start

### Generate Traces (3 Ways)

#### **Method 1: Quick Command** (Fastest)
```bash
python interactive_qa_with_logs.py \
  --context "Your context here" \
  --question "Your question here" \
  --format pretty
```

**Output:**
```
✅ Trace saved to: trace_logs\traces_20251031_132721.json
```

#### **Method 2: Interactive Mode**
```bash
python interactive_qa_with_logs.py
```
Follow the prompts to enter context, questions, and choose format.

#### **Method 3: JSONL Format** (For large datasets)
```bash
python interactive_qa_with_logs.py \
  --context "..." \
  --question "..." \
  --format jsonl
```

---

## 📁 Trace File Formats

### **Format 1: Pretty JSON** (Human-readable)

**File:** `trace_logs/traces_YYYYMMDD_HHMMSS.json`

**Structure:**
```json
{
  "session_id": "20251031_132721",
  "created_at": "2025-10-31T13:27:23.049310",
  "total_traces": 2,
  "traces": [
    {
      "session_id": "20251031_132721",
      "timestamp": "2025-10-31T13:27:23.046972",
      "trace_info": {
        "name": "interactive_qa_session",
        "trace_id": "d55550ddf315e641d157ff5b44b998b3",
        "span_id": "c3efd53bdff73643",
        "parent_id": null
      },
      "timing": {
        "start_time": "1761897442689189400",
        "end_time": "1761897443046972600",
        "duration_ms": 357.78
      },
      "attributes": {
        "session_id": "20251031_132721",
        "question": "What does Groq provide?",
        "question_type": "factual",
        "context_length": 92,
        "final_reward": 0.0
      },
      "status": "StatusCode.UNSET"
    }
  ]
}
```

✅ **Best for:** Reading, debugging, manual inspection

### **Format 2: JSONL** (Compact, one line per trace)

**File:** `trace_logs/traces_YYYYMMDD_HHMMSS.jsonl`

**Structure:**
```json
{"session_id": "20251031_132721", "trace_info": {...}, "timing": {...}}
{"session_id": "20251031_132721", "trace_info": {...}, "timing": {...}}
```

✅ **Best for:** Large datasets, log analysis tools, streaming

---

## 🔍 View Traces

### **Method 1: Trace Viewer** (Interactive)
```bash
python view_trace_logs.py
```

**Features:**
- List all trace files
- View summary statistics
- Inspect individual traces
- Export to CSV
- Q&A session analysis

### **Method 2: Direct File View**
```bash
# Pretty JSON
cat trace_logs/traces_20251031_132721.json

# JSONL (one trace per line)
cat trace_logs/traces_20251031_132721.jsonl | head -5
```

### **Method 3: Python Code**
```python
import json

# Read pretty JSON
with open('trace_logs/traces_20251031_132721.json', 'r') as f:
    data = json.load(f)
    print(f"Total traces: {data['total_traces']}")
    for trace in data['traces']:
        print(f"- {trace['trace_info']['name']}: {trace['timing']['duration_ms']}ms")
```

---

## 📊 What's Captured in Traces

### Session-Level Information
```json
"session_id": "20251031_132721"
"created_at": "2025-10-31T13:27:23.049310"
"total_traces": 2
```

### Trace Information
```json
"trace_info": {
  "name": "interactive_qa_session",      // Operation name
  "trace_id": "d55550ddf315e641...",     // Links related operations
  "span_id": "c3efd53bdff73643",         // Unique span ID
  "parent_id": null                       // Parent span (if nested)
}
```

### Timing Information
```json
"timing": {
  "start_time": "1761897442689189400",   // Nanoseconds
  "end_time": "1761897443046972600",     // Nanoseconds
  "duration_ms": 357.78                   // Milliseconds
}
```

### Q&A Attributes
```json
"attributes": {
  "session_id": "20251031_132721",
  "question": "What does Groq provide?",
  "question_type": "factual",
  "context_length": 92,
  "final_reward": 0.0,
  "answer": "Groq provides ultra-fast LLM inference.",
  "model": "llama-3.3-70b-versatile"
}
```

### Status
```json
"status": "StatusCode.UNSET"              // or "OK", "ERROR"
```

---

## 💡 Usage Examples

### Example 1: Single Question with Traces

```bash
python interactive_qa_with_logs.py \
  --context "Agent Lightning is a training framework by Microsoft Research" \
  --question "What is Agent Lightning?" \
  --format pretty
```

**Generated File:** `trace_logs/traces_20251031_132721.json`

**Contains:**
- Question asked
- Context provided
- Answer generated
- Quality score
- Processing time
- Model used

### Example 2: Multiple Questions (Interactive)

```bash
python interactive_qa_with_logs.py
```

**Session Flow:**
1. Ask question 1 → Logged
2. Ask question 2 → Logged
3. Ask question 3 → Logged
4. Exit

**Result:** Single JSON file with all 3 interactions

### Example 3: View Traces

```bash
python view_trace_logs.py
```

**Menu:**
```
1. Show Summary          → Quick stats
2. Show All Traces       → Full details
3. Show Specific Trace   → Pick one trace
4. Show Q&A Sessions     → Q&A specific info
5. Export to CSV         → For Excel/analysis
6. Exit
```

### Example 4: Analyze Performance

```python
import json

with open('trace_logs/traces_20251031_132721.json', 'r') as f:
    data = json.load(f)

# Calculate average response time
durations = [t['timing']['duration_ms'] for t in data['traces']]
avg_duration = sum(durations) / len(durations)

print(f"Average response time: {avg_duration:.2f}ms")

# Find slowest operation
slowest = max(data['traces'], key=lambda t: t['timing']['duration_ms'])
print(f"Slowest: {slowest['trace_info']['name']} - {slowest['timing']['duration_ms']:.2f}ms")
```

---

## 📈 Use Cases

### 1. **Performance Analysis**
Track response times over multiple questions:
```python
# Extract all durations
durations = [trace['timing']['duration_ms'] for trace in traces]

# Statistics
print(f"Min: {min(durations)}ms")
print(f"Max: {max(durations)}ms")
print(f"Avg: {sum(durations)/len(durations):.2f}ms")
```

### 2. **Quality Monitoring**
Track reward scores:
```python
rewards = [
    trace['attributes']['final_reward']
    for trace in traces
    if 'final_reward' in trace['attributes']
]

print(f"Average quality: {sum(rewards)/len(rewards):.3f}")
```

### 3. **Debugging**
Find failed operations:
```python
errors = [
    trace for trace in traces
    if 'ERROR' in trace['status']
]

print(f"Failed operations: {len(errors)}")
```

### 4. **Model Comparison**
Compare different question types:
```python
by_type = {}
for trace in traces:
    q_type = trace['attributes'].get('question_type', 'unknown')
    duration = trace['timing']['duration_ms']

    if q_type not in by_type:
        by_type[q_type] = []
    by_type[q_type].append(duration)

for q_type, durations in by_type.items():
    avg = sum(durations) / len(durations)
    print(f"{q_type}: {avg:.2f}ms average")
```

---

## 🔧 Advanced Features

### Custom Trace Analysis

```python
import json
from pathlib import Path

def analyze_session(session_id):
    """Analyze a specific session."""
    trace_file = Path(f'trace_logs/traces_{session_id}.json')

    with open(trace_file, 'r') as f:
        data = json.load(f)

    print(f"Session: {data['session_id']}")
    print(f"Created: {data['created_at']}")
    print(f"Total Traces: {data['total_traces']}")

    # Analyze each trace
    for trace in data['traces']:
        name = trace['trace_info']['name']
        duration = trace['timing']['duration_ms']
        print(f"  {name}: {duration:.2f}ms")

# Use it
analyze_session('20251031_132721')
```

### Export to CSV for Excel

```bash
python view_trace_logs.py
# Choose option 5: Export to CSV
```

**Result:** `traces_export_20251031_132721.csv`

Open in Excel for:
- Charts and graphs
- Pivot tables
- Statistical analysis

### Real-Time Monitoring

```python
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class TraceMonitor(FileSystemEventHandler):
    def on_created(self, event):
        if event.src_path.endswith('.json'):
            print(f"New trace file: {event.src_path}")
            # Process the file

# Monitor trace_logs directory
observer = Observer()
observer.schedule(TraceMonitor(), './trace_logs', recursive=False)
observer.start()
```

---

## 📊 Trace Viewer Features

### Feature 1: Summary View
```
Total Traces: 5
Session ID: 20251031_132721
Duration: 357.78ms - 1205.43ms

Trace Types:
  - interactive_qa_session: 3
  - process_question: 3
  - calculate_reward: 2

Total Duration: 4523.67ms
```

### Feature 2: Detailed View
```
TRACE #1
────────────────────────────────────────────────────────────────
Operation: interactive_qa_session
Trace ID: d55550ddf315e641d157ff5b44b998b3
Span ID: c3efd53bdff73643

Timing:
  Duration: 357.78ms

Attributes:
  question: What does Groq provide?
  question_type: factual
  context_length: 92
  final_reward: 0.0
```

### Feature 3: Q&A Sessions
```
SESSION #1
────────────────────────────────────────────────────────────────
Question: What does Groq provide?
Type: factual
Context Length: 92 characters
Quality Score: 0.0
Duration: 357.78ms
```

---

## 🎓 Best Practices

### 1. **Use Descriptive Contexts**
```bash
# Good
--context "Agent Lightning is a training framework by Microsoft Research for optimizing AI agents through reinforcement learning."

# Better
--context "Agent Lightning, developed by Microsoft Research, is a comprehensive training framework that optimizes AI agents using reinforcement learning algorithms like APO and VERL."
```

### 2. **Choose Right Format**

**Pretty JSON:**
- ✅ Few questions (< 10)
- ✅ Manual inspection
- ✅ Debugging

**JSONL:**
- ✅ Many questions (> 10)
- ✅ Automated analysis
- ✅ Continuous logging

### 3. **Regular Analysis**
```bash
# Daily review
python view_trace_logs.py

# Export for reporting
python view_trace_logs.py
# Choose option 5: Export to CSV
```

### 4. **Archive Old Logs**
```bash
# Move old logs
mkdir trace_logs/archive
mv trace_logs/traces_202510*.json trace_logs/archive/
```

---

## 🐛 Troubleshooting

### Issue: No trace files generated

**Solution:**
```bash
# Check directory exists
ls trace_logs/

# If not, create it
mkdir trace_logs

# Run with verbose output
python interactive_qa_with_logs.py --context "test" --question "test?"
```

### Issue: Can't read trace file

**Solution:**
```bash
# Check file exists
ls trace_logs/

# Check file permissions
chmod 644 trace_logs/traces_*.json

# Validate JSON
python -m json.tool trace_logs/traces_20251031_132721.json
```

### Issue: Large trace files

**Solution:**
```bash
# Use JSONL format
--format jsonl

# Archive old files
mv old_traces.json archive/

# Compress old files
gzip archive/traces_*.json
```

---

## 📚 Summary

### Generate Traces
```bash
# Quick mode
python interactive_qa_with_logs.py -c "context" -q "question?" -f pretty

# Interactive mode
python interactive_qa_with_logs.py
```

### View Traces
```bash
# Viewer
python view_trace_logs.py

# Direct view
cat trace_logs/traces_*.json
```

### Analyze Traces
```python
import json

with open('trace_logs/traces_20251031_132721.json') as f:
    data = json.load(f)
    # Your analysis here
```

### File Locations
```
trace_logs/
├── traces_20251031_132721.json       (Pretty JSON)
├── traces_20251031_132721.jsonl      (JSONL)
└── traces_export_20251031_132721.csv (Exported CSV)
```

---

## ✅ Quick Reference

| Command | Purpose |
|---------|---------|
| `python interactive_qa_with_logs.py` | Start interactive mode |
| `python interactive_qa_with_logs.py -c "..." -q "..." -f pretty` | Quick mode with pretty JSON |
| `python interactive_qa_with_logs.py -c "..." -q "..." -f jsonl` | Quick mode with JSONL |
| `python view_trace_logs.py` | View trace logs |
| `python view_trace_logs.py SESSION_ID` | View specific session |
| `cat trace_logs/traces_*.json` | View JSON file |
| `ls trace_logs/` | List all trace files |

---

**🎉 You now have complete trace logging for your Q&A agent!**

Every interaction is captured with:
- ✅ Question and answer
- ✅ Quality scores
- ✅ Processing times
- ✅ Model information
- ✅ Session tracking

Start logging traces now! 📊
