# 🚀 How to Run and Test the Code

## Quick Start (No API Key Needed)

### Option 1: Run Tests Without API Keys ✅ RECOMMENDED

These tests validate everything works WITHOUT making actual API calls:

```bash
# Test the original implementation (OpenAI GPT-4 structure)
python test_implementation.py

# Test the LangChain + Groq implementation
python test_groq_agent.py
```

**Expected Output**: All tests should pass ✅

---

## Running with Real API Calls

### Setup 1: Get a FREE Groq API Key (Recommended - Fast & Free)

1. **Sign up at Groq Console**
   - Visit: https://console.groq.com/
   - Create free account (no credit card required)
   - Go to "API Keys" section
   - Click "Create API Key"
   - Copy your key

2. **Add to .env file**

   You have `.env` file open - add this line:
   ```bash
   GROQ_API_KEY=your_actual_groq_key_here
   ```

3. **Run the agent**
   ```bash
   python langchain_groq_agent.py
   ```

### Setup 2: Use OpenAI API Key (If you have one)

1. **Get OpenAI API Key**
   - Visit: https://platform.openai.com/api-keys
   - Create API key
   - Copy your key

2. **Add to .env file**
   ```bash
   OPENAI_API_KEY=your_actual_openai_key_here
   ```

3. **Run the agent**
   ```bash
   python comprehension_qa_agent.py
   ```

---

## Step-by-Step Testing Guide

### ✅ Step 1: Verify Installation

```bash
# Check Python version (should be 3.8+)
python --version

# Check if packages are installed
python -c "import langchain_groq; print('✓ LangChain-Groq installed')"
python -c "import openai; print('✓ OpenAI installed')"
```

### ✅ Step 2: Run Tests (No API Keys Required)

```bash
cd C:\Users\nayak\Documents\agent_lightning

# Test main implementation
python test_implementation.py
```

**Expected Output:**
```
================================================================================
TESTING COMPREHENSION Q&A AGENT IMPLEMENTATION
================================================================================

[TEST 1] Task Definition
--------------------------------------------------------------------------------
✓ Created task: test_001
...

✓ PASS Task Definition
✓ PASS Prompt Templates
✓ PASS Content Tools
...

10/10 tests passed (100%)
```

```bash
# Test Groq implementation
python test_groq_agent.py
```

**Expected Output:**
```
================================================================================
TESTING LANGCHAIN + GROQ Q&A AGENT
================================================================================

✓ PASS Import Modules
✓ PASS Task Creation
...

11/11 tests passed (100%)
```

### ✅ Step 3: Run with Groq (Fast & Free)

```bash
# 1. Make sure .env has GROQ_API_KEY
cat .env  # (or type .env on Windows)

# 2. Run the agent
python langchain_groq_agent.py
```

**Expected Output:**
```
================================================================================
LANGCHAIN + GROQ Q&A AGENT
Model: Llama 3.3 70B Versatile
================================================================================

Initializing LangChain + Groq agent...
✓ Agent initialized

Processing 3 questions...

================================================================================
QUESTION: What is Agent Lightning?
TYPE: factual
================================================================================

ANSWER: Agent Lightning is a training framework developed by...

✓ Question answered successfully
Reward: 0.950

...

================================================================================
RESULTS SUMMARY
================================================================================

Total tasks: 3
Average reward: 0.850
Best reward: 0.950
Worst reward: 0.750
```

### ✅ Step 4: Run Examples

```bash
# Run all Groq examples (8 different scenarios)
python langchain_groq_examples.py

# Run original implementation examples
python example_usage.py
```

### ✅ Step 5: Run Observability Demo

```bash
# See how traces are collected
python traces_and_observability.py
```

---

## Common Commands Cheat Sheet

```bash
# Test without API (always works)
python test_implementation.py
python test_groq_agent.py

# Run with Groq (needs GROQ_API_KEY)
python langchain_groq_agent.py
python langchain_groq_examples.py

# Run with OpenAI (needs OPENAI_API_KEY)
python comprehension_qa_agent.py
python example_usage.py

# See trace collection
python traces_and_observability.py

# Check environment
cat .env  # View your API keys
```

---

## Troubleshooting

### Issue 1: "No module named 'langchain_groq'"

**Solution:**
```bash
uv pip install langchain-groq langchain langchain-core
```

### Issue 2: "GROQ_API_KEY not found"

**Solution:**
1. Open `.env` file
2. Add: `GROQ_API_KEY=your_key_here`
3. Save the file
4. Run again

### Issue 3: "Invalid API key"

**Solution:**
- Double-check key is correct (no extra spaces)
- Regenerate key at https://console.groq.com/
- Make sure .env file is in the same directory

### Issue 4: Import errors

**Solution:**
```bash
# Reinstall packages
uv pip install --force-reinstall langchain-groq openai opentelemetry-api opentelemetry-sdk python-dotenv
```

### Issue 5: Unicode errors on Windows

**Solution:**
Already fixed in the code! UTF-8 encoding is handled automatically.

---

## Testing Scenarios

### Scenario 1: Quick Validation (No API)
```bash
python test_implementation.py && python test_groq_agent.py
```
✅ Tests complete implementation without API calls

### Scenario 2: Test with Groq (Free & Fast)
```bash
# Set API key in .env first
python langchain_groq_agent.py
```
✅ Real LLM inference with ultra-fast Groq

### Scenario 3: Compare Both Implementations
```bash
# Run Groq version
python langchain_groq_agent.py > groq_results.txt

# Run OpenAI version (if you have key)
python comprehension_qa_agent.py > openai_results.txt

# Compare
diff groq_results.txt openai_results.txt
```
✅ Compare speed and quality

### Scenario 4: Full Test Suite
```bash
# Run everything
python test_implementation.py
python test_groq_agent.py
python traces_and_observability.py
python langchain_groq_examples.py
```
✅ Complete validation

---

## Interactive Python Testing

You can also test components interactively:

```bash
# Start Python
python

# Then in Python:
```

```python
# Test without API
from langchain_groq_agent import ComprehensionTask, GroqQARewardCalculator

task = ComprehensionTask(
    question="What is testing?",
    context="Testing validates code works correctly.",
    reference_answer="Code validation"
)

reward = GroqQARewardCalculator.calculate_reward(
    answer="Testing validates code works correctly",
    reference_answer=task.reference_answer,
    question=task.question,
    context=task.context,
    tracer=None
)

print(f"Reward: {reward:.3f}")
# Expected: Reward: 1.000
```

---

## API Key Management

### Current .env File Structure

Your `.env` should look like:
```bash
# Groq API Key (get from https://console.groq.com/)
GROQ_API_KEY=your_groq_key_here

# OpenAI API Key (optional, get from https://platform.openai.com/)
OPENAI_API_KEY=your_openai_key_here
```

### Verify API Keys Are Loaded

```python
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(f'Groq: {bool(os.getenv(\"GROQ_API_KEY\"))}'); print(f'OpenAI: {bool(os.getenv(\"OPENAI_API_KEY\"))}')"
```

**Expected Output:**
```
Groq: True
OpenAI: True
```

---

## What Each File Does

| File | Purpose | Needs API Key? |
|------|---------|----------------|
| `test_implementation.py` | Tests original implementation | ❌ No |
| `test_groq_agent.py` | Tests Groq implementation | ❌ No |
| `langchain_groq_agent.py` | Run Groq agent | ✅ Yes (Groq) |
| `langchain_groq_examples.py` | 8 Groq examples | ✅ Yes (Groq) |
| `comprehension_qa_agent.py` | Run OpenAI agent | ✅ Yes (OpenAI) |
| `example_usage.py` | Original examples | ✅ Yes (OpenAI) |
| `traces_and_observability.py` | Trace demo | ❌ No |

---

## Performance Testing

### Test Groq Speed

```bash
time python langchain_groq_agent.py
```

Expected: ~5-10 seconds total (including imports)
Per-question: ~200-500ms

### Test Reward Calculation

```bash
python -c "
from langchain_groq_agent import GroqQARewardCalculator

# Perfect answer
reward = GroqQARewardCalculator.calculate_reward(
    'Groq provides ultra-fast LLM inference using LPU chips',
    'Groq provides fast inference',
    'What is Groq?',
    'Groq provides ultra-fast LLM inference using LPU chips.',
    None
)
print(f'Perfect answer reward: {reward:.3f}')

# Poor answer
reward = GroqQARewardCalculator.calculate_reward(
    'I dont know',
    'Groq provides fast inference',
    'What is Groq?',
    'Groq provides ultra-fast LLM inference.',
    None
)
print(f'Poor answer reward: {reward:.3f}')
"
```

---

## Recommended Testing Order

1. **Start with tests (no API needed)**
   ```bash
   python test_groq_agent.py
   ```

2. **Get free Groq API key**
   - Visit https://console.groq.com/
   - Add to `.env`

3. **Run basic agent**
   ```bash
   python langchain_groq_agent.py
   ```

4. **Try all examples**
   ```bash
   python langchain_groq_examples.py
   ```

5. **Explore traces**
   ```bash
   python traces_and_observability.py
   ```

---

## Need More Help?

- 📖 **Main docs**: `README.md`
- 🚀 **Quick start**: `QUICKSTART.md`
- 🦙 **Groq guide**: `LANGCHAIN_GROQ_README.md`
- 📊 **Test results**: `INSTALLATION_VERIFICATION.md`
- 🎯 **Summary**: `FINAL_SUMMARY.md`

---

## ✅ Success Checklist

- [ ] Tests pass: `python test_groq_agent.py`
- [ ] API key in `.env` file
- [ ] Agent runs: `python langchain_groq_agent.py`
- [ ] Examples work: `python langchain_groq_examples.py`
- [ ] Understand how to customize prompts
- [ ] Ready for production use!

---

**You're all set! Start with the tests, then add your Groq API key to see it in action! 🚀**
