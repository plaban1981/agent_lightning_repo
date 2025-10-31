# 🚀 Quick Start: JSON Trace Logging

## ⚡ 3-Step Process

### Step 1: Run Q&A with Trace Logging
```bash
python interactive_qa_with_logs.py \
  --context "Groq provides ultra-fast LLM inference using custom LPU chips." \
  --question "What does Groq provide?" \
  --format pretty
```

### Step 2: Check Generated File
```bash
ls trace_logs/
```

**Output:**
```
traces_20251031_132721.json  (1.5 KB)
```

### Step 3: View Traces
```bash
python view_trace_logs.py
```

---

## 📊 What You Get

### JSON File Structure
```json
{
  "session_id": "20251031_132721",
  "created_at": "2025-10-31T13:27:23",
  "total_traces": 2,
  "traces": [
    {
      "trace_info": {
        "name": "interactive_qa_session",
        "trace_id": "d55550ddf315e641d157ff5b44b998b3"
      },
      "timing": {
        "duration_ms": 357.78
      },
      "attributes": {
        "question": "What does Groq provide?",
        "answer": "Groq provides ultra-fast LLM inference.",
        "final_reward": 0.0,
        "model": "llama-3.3-70b-versatile"
      }
    }
  ]
}
```

### Trace Information Captured

✅ **Question Details**
- Question text
- Question type (factual/analytical/inferential)
- Context length

✅ **Answer Details**
- Generated answer
- Quality score (0.0 to 1.0)
- Model used

✅ **Performance Metrics**
- Start time
- End time
- Duration in milliseconds

✅ **Session Tracking**
- Unique session ID
- Timestamp
- Trace relationships (parent/child spans)

---

## 🎯 Common Commands

### Generate Traces

```bash
# Pretty JSON (readable)
python interactive_qa_with_logs.py \
  -c "Your context" \
  -q "Your question?" \
  -f pretty

# JSONL (compact, one line per trace)
python interactive_qa_with_logs.py \
  -c "Your context" \
  -q "Your question?" \
  -f jsonl

# Interactive mode (multiple questions)
python interactive_qa_with_logs.py
```

### View Traces

```bash
# Interactive viewer
python view_trace_logs.py

# View specific session
python view_trace_logs.py 20251031_132721

# Direct file view
cat trace_logs/traces_20251031_132721.json

# Pretty print JSON
python -m json.tool trace_logs/traces_20251031_132721.json
```

### Analyze Traces

```python
import json

# Load traces
with open('trace_logs/traces_20251031_132721.json', 'r') as f:
    data = json.load(f)

# Get statistics
print(f"Total traces: {data['total_traces']}")
print(f"Session ID: {data['session_id']}")

# Analyze each trace
for trace in data['traces']:
    print(f"Operation: {trace['trace_info']['name']}")
    print(f"Duration: {trace['timing']['duration_ms']}ms")
    print(f"Question: {trace['attributes'].get('question', 'N/A')}")
    print(f"Reward: {trace['attributes'].get('final_reward', 'N/A')}")
    print()
```

---

## 📁 File Locations

```
agent_lightning/
├── interactive_qa_with_logs.py      # Main script
├── view_trace_logs.py               # Viewer
├── TRACE_LOGGING_GUIDE.md           # Full guide
└── trace_logs/                      # Generated logs
    ├── traces_20251031_132721.json  # Pretty JSON
    └── traces_20251031_132721.jsonl # JSONL
```

---

## 💡 Use Cases

### 1. Performance Monitoring
Track how long each question takes:
```bash
python interactive_qa_with_logs.py -c "..." -q "Question 1?"
python interactive_qa_with_logs.py -c "..." -q "Question 2?"
python interactive_qa_with_logs.py -c "..." -q "Question 3?"

# View all durations
python view_trace_logs.py
# Choose option 1: Show Summary
```

### 2. Quality Analysis
Monitor answer quality over time:
```python
import json

rewards = []
for file in Path('trace_logs').glob('*.json'):
    with open(file) as f:
        data = json.load(f)
        for trace in data['traces']:
            if 'final_reward' in trace['attributes']:
                rewards.append(trace['attributes']['final_reward'])

print(f"Average quality: {sum(rewards)/len(rewards):.3f}")
```

### 3. Debugging
Find problematic questions:
```python
import json

low_quality = []
for file in Path('trace_logs').glob('*.json'):
    with open(file) as f:
        data = json.load(f)
        for trace in data['traces']:
            reward = trace['attributes'].get('final_reward', 1.0)
            if reward < 0.5:
                low_quality.append({
                    'question': trace['attributes'].get('question'),
                    'reward': reward
                })

print(f"Low quality answers: {len(low_quality)}")
for item in low_quality:
    print(f"  Q: {item['question']} (Score: {item['reward']:.3f})")
```

---

## 📊 Viewer Features

When you run `python view_trace_logs.py`, you get:

```
📊 VIEW OPTIONS

1. Show Summary          → Quick stats (trace count, duration)
2. Show All Traces       → Full details of every trace
3. Show Specific Trace   → Inspect one trace in detail
4. Show Q&A Sessions     → Q&A specific information
5. Export to CSV         → For Excel/analysis
6. Exit
```

**Example Output:**
```
TRACE SUMMARY
════════════════════════════════════════════════════════════════════════════════
Total Traces: 2
Session ID: 20251031_132721
Total Duration: 715.56ms

Trace Types:
  - interactive_qa_session: 1
  - process_question: 1
```

---

## 🔍 Example Session

```bash
# Step 1: Generate trace
$ python interactive_qa_with_logs.py \
    --context "Agent Lightning is a training framework" \
    --question "What is Agent Lightning?" \
    --format pretty

✅ Trace saved to: trace_logs/traces_20251031_132721.json

# Step 2: View trace
$ cat trace_logs/traces_20251031_132721.json
{
  "session_id": "20251031_132721",
  "total_traces": 2,
  "traces": [...]
}

# Step 3: Analyze with viewer
$ python view_trace_logs.py

Choose option: 1  # Show Summary
Choose option: 4  # Show Q&A Sessions
Choose option: 6  # Exit
```

---

## ⚙️ Configuration

### Change Log Directory

Edit `interactive_qa_with_logs.py`:
```python
# Line 133
self.logs_dir = Path('./trace_logs')  # Change this path
```

### Change Log Format

```bash
# Pretty JSON (default)
--format pretty

# JSONL (compact)
--format jsonl
```

### Custom File Names

Automatic naming: `traces_{YYYYMMDD_HHMMSS}.json`

Example: `traces_20251031_132721.json`

---

## 📈 Integration Examples

### With Python Scripts

```python
from interactive_qa_with_logs import InteractiveQAAgentWithLogs

# Initialize
agent = InteractiveQAAgentWithLogs(log_format='pretty')

# Ask multiple questions
questions = [
    ("Context 1", "Question 1?"),
    ("Context 2", "Question 2?"),
    ("Context 3", "Question 3?"),
]

for context, question in questions:
    result = agent.ask_question(context, question)
    print(f"Q: {question}")
    print(f"A: {result['answer']}")
    print(f"Score: {result['reward']:.3f}\n")

# All traces saved to single file
print(f"Traces: {agent.get_log_file_path()}")
```

### With Bash Scripts

```bash
#!/bin/bash

# batch_qa.sh - Process multiple Q&As with logging

CONTEXTS=(
    "Context 1..."
    "Context 2..."
    "Context 3..."
)

QUESTIONS=(
    "Question 1?"
    "Question 2?"
    "Question 3?"
)

for i in ${!CONTEXTS[@]}; do
    python interactive_qa_with_logs.py \
        --context "${CONTEXTS[$i]}" \
        --question "${QUESTIONS[$i]}" \
        --format jsonl
done

echo "All traces generated!"
ls -lh trace_logs/
```

---

## 🎓 Best Practices

1. **Use Pretty JSON** for debugging (< 10 questions)
2. **Use JSONL** for production (> 10 questions)
3. **Archive old logs** regularly
4. **Export to CSV** for reporting
5. **Monitor performance** with traces

---

## 📞 Need Help?

**Full Documentation:**
- 📖 `TRACE_LOGGING_GUIDE.md` - Complete guide
- 🚀 `HOW_TO_RUN.md` - General usage
- 📊 This file - Quick reference

**Files:**
- `interactive_qa_with_logs.py` - Main script (24 KB)
- `view_trace_logs.py` - Viewer (9 KB)

---

## ✅ Checklist

- [ ] Run with trace logging: `python interactive_qa_with_logs.py`
- [ ] Check generated file: `ls trace_logs/`
- [ ] View traces: `python view_trace_logs.py`
- [ ] Understand JSON structure
- [ ] Try both formats (pretty and jsonl)
- [ ] Export to CSV
- [ ] Integrate into your workflow

---

**🎉 You're all set! Start logging traces for every Q&A interaction!**

```bash
# Try it now!
python interactive_qa_with_logs.py \
  -c "Your context here" \
  -q "Your question here?" \
  -f pretty
```
