# 🎮 Interactive Q&A Agent - User Guide

## Quick Start

### Method 1: Interactive Mode (Recommended)

Simply run:
```bash
python interactive_qa.py
```

You'll be guided through:
1. Providing context (type or use examples)
2. Asking your question
3. Choosing question type
4. Getting the answer with quality score

### Method 2: Quick Mode (Command Line)

Run with arguments for instant results:
```bash
python interactive_qa.py --context "Your context here" --question "Your question here"
```

---

## Interactive Mode Features

### Step 1: Provide Context 📄

**Option A: Type Your Own**
```
Enter your context text:
(Press Enter twice when done, or type 'DONE' on a new line)
--------------------------------------------------------------------------------
[Paste or type your text here]
```

**Option B: Use Example**
Choose from pre-loaded examples:
1. Agent Lightning Framework
2. Groq LLM Inference
3. Python Programming Language

### Step 2: Ask Question ❓

```
Enter your question: What is Agent Lightning?
```

Examples:
- "What is the main topic?"
- "How does this work?"
- "Why is this important?"
- "Who developed this?"

### Step 3: Choose Question Type 🎯

**1. FACTUAL (Default)**
- Direct facts from text
- Example: "Who developed Agent Lightning?"
- Best for: Names, dates, definitions

**2. ANALYTICAL**
- Requires reasoning
- Example: "How does Agent Lightning work?"
- Best for: Processes, comparisons, mechanisms

**3. INFERENTIAL**
- Makes inferences
- Example: "Why might this be useful?"
- Best for: Implications, predictions, benefits

### Step 4: Reference Answer (Optional) 📊

Provide expected answer to get quality scoring:
```
Enter expected answer: A training framework by Microsoft Research
```

Scoring breakdown:
- 0.0 - 0.3: Poor answer
- 0.3 - 0.6: Fair answer
- 0.6 - 0.8: Good answer
- 0.8 - 1.0: Excellent answer

---

## Usage Examples

### Example 1: Simple Question

```bash
python interactive_qa.py
```

**Flow:**
```
1. Choose input method: 2 (example)
2. Choose example: 1 (Agent Lightning)
3. Enter question: What is Agent Lightning?
4. Choose type: 1 (factual)
5. Reference answer: n (skip)
```

**Result:**
```
✨ ANSWER
================================================================================

Agent Lightning is a training framework developed by Microsoft Research
designed to optimize AI agents through reinforcement learning...

📊 METADATA
================================================================================
Quality Score: 0.950 / 1.000
```

### Example 2: Custom Content

```bash
python interactive_qa.py
```

**Flow:**
```
1. Choose input method: 1 (type)
2. Enter context: [Paste your document]
3. Enter question: Summarize the key points
4. Choose type: 2 (analytical)
5. Reference answer: y, [Your expected answer]
```

### Example 3: Quick Command Line

```bash
python interactive_qa.py \
  --context "Python is a programming language created by Guido van Rossum." \
  --question "Who created Python?" \
  --type factual
```

**Result:**
```
Answer: Guido van Rossum created Python.
Quality Score: 1.000 / 1.000
```

---

## Command Line Options

### Full Syntax
```bash
python interactive_qa.py [OPTIONS]
```

### Options

| Option | Short | Description | Example |
|--------|-------|-------------|---------|
| `--context` | `-c` | Context text | `--context "Your text here"` |
| `--question` | `-q` | Question to ask | `--question "What is this?"` |
| `--type` | `-t` | Question type | `--type analytical` |
| `--reference` | `-r` | Expected answer | `--reference "The answer"` |

### Examples

**Basic usage:**
```bash
python interactive_qa.py -c "Paris is the capital of France." -q "What is the capital of France?"
```

**With question type:**
```bash
python interactive_qa.py \
  -c "AI is transforming industries." \
  -q "How might AI impact jobs?" \
  -t inferential
```

**With reference answer:**
```bash
python interactive_qa.py \
  -c "Water boils at 100°C." \
  -q "At what temperature does water boil?" \
  -r "100 degrees Celsius" \
  -t factual
```

---

## Tips for Best Results

### Writing Good Context

✅ **Do:**
- Include relevant details
- Keep it focused on the topic
- Use complete sentences
- Provide enough information

❌ **Don't:**
- Use extremely long texts (>5000 chars)
- Mix unrelated topics
- Use incomplete fragments

### Asking Good Questions

✅ **Do:**
- Be specific
- Match question type to your need
- Ask one thing at a time

❌ **Don't:**
- Ask multiple questions at once
- Be too vague
- Ask about information not in context

### Choosing Question Type

**Use FACTUAL when:**
- Asking for specific facts
- Looking for definitions
- Finding who/what/when/where

**Use ANALYTICAL when:**
- Asking how something works
- Comparing things
- Understanding processes

**Use INFERENTIAL when:**
- Asking why something matters
- Predicting implications
- Drawing conclusions

---

## Sample Session

Here's a complete example session:

```
================================================================================
🤖 INTERACTIVE COMPREHENSION Q&A AGENT
================================================================================

Ask questions about any text content!

✓ Using Groq Llama 3.3 70B (Ultra-fast inference)

🔄 Initializing agent...
✓ Agent ready!

================================================================================
🚀 NEW QUESTION
================================================================================

================================================================================
📄 STEP 1: Provide Context
================================================================================

Choose input method:
1. Type/paste text directly
2. Use example context

Your choice (1 or 2): 2

Example contexts:
1. Agent Lightning Framework
2. Groq LLM Inference
3. Python Programming Language

Choose example (1, 2, or 3): 2

✓ Using example context
✓ Context loaded (324 characters)

================================================================================
❓ STEP 2: Ask Your Question
================================================================================

📝 Enter your question: What makes Groq fast?

================================================================================
🎯 STEP 3: Choose Question Type
================================================================================

Question Types:

1. FACTUAL (Default)
2. ANALYTICAL
3. INFERENTIAL

Choose type (1, 2, or 3) [default: 1]: 2

✓ Using ANALYTICAL question type

================================================================================
📊 STEP 4: Reference Answer (Optional)
================================================================================

Provide expected answer for quality scoring?
(y/n) [default: n]: n

✓ Skipping reference answer

================================================================================
🤔 PROCESSING...
================================================================================

Analyzing your question with Groq Llama 3.3 70B Versatile...

================================================================================
✨ ANSWER
================================================================================

Groq achieves fast inference speeds through its custom LPU (Language Processing
Unit) chips, which are specifically optimized for large language models. This
specialized hardware architecture delivers speeds up to 10x faster than
traditional GPU-based solutions, enabling sub-100ms latency.

================================================================================
📊 METADATA
================================================================================

Task ID:       interactive_20251031_120530
Question Type: analytical
Model Used:    llama-3.3-70b-versatile
Quality Score: 0.823 / 1.000

Score Breakdown:
- 0.0 - 0.3: Poor answer
- 0.3 - 0.6: Fair answer
- 0.6 - 0.8: Good answer
- 0.8 - 1.0: Excellent answer

================================================================================
❓ Ask another question?
================================================================================

Continue? (y/n) [default: y]: n

================================================================================
👋 Thanks for using Interactive Q&A Agent!
================================================================================
```

---

## Keyboard Shortcuts

- `Ctrl+C` - Exit at any time
- `Ctrl+D` - End multi-line input (alternative to DONE)
- `Enter` twice - End multi-line input

---

## Troubleshooting

### "No API key found"

**Solution:**
```bash
# Get free Groq API key
https://console.groq.com/

# Add to .env file
echo "GROQ_API_KEY=your_key_here" >> .env

# Run again
python interactive_qa.py
```

### "Context too long"

**Solution:**
- Keep context under 5000 characters
- Focus on relevant sections
- Summarize if needed

### "Poor quality score"

**Possible causes:**
- Question not answerable from context
- Context lacks relevant information
- Question type mismatch

**Solution:**
- Add more detail to context
- Rephrase question
- Try different question type

---

## Advanced Features

### Multiple Questions on Same Context

1. Provide context once
2. Ask multiple questions
3. Keep choosing "y" to continue

### Compare Question Types

Try same question with different types:
```bash
# Factual
python interactive_qa.py -c "..." -q "What is X?" -t factual

# Analytical
python interactive_qa.py -c "..." -q "What is X?" -t analytical

# Inferential
python interactive_qa.py -c "..." -q "What is X?" -t inferential
```

### Batch Processing

Create a script:
```bash
#!/bin/bash
CONTEXT="Your context here"

python interactive_qa.py -c "$CONTEXT" -q "Question 1?" -t factual
python interactive_qa.py -c "$CONTEXT" -q "Question 2?" -t analytical
python interactive_qa.py -c "$CONTEXT" -q "Question 3?" -t inferential
```

---

## Quality Scoring Explained

The score (0.0 - 1.0) is based on:

1. **Relevance (40%)** - How well answer addresses question
2. **Grounding (30%)** - How much answer uses context
3. **Similarity (30%)** - Match to reference answer (if provided)

**Example Scores:**
- **1.000** - Perfect answer, matches reference exactly
- **0.850** - Excellent, captures key points
- **0.650** - Good, correct but missing some detail
- **0.450** - Fair, partially correct
- **0.200** - Poor, mostly incorrect

---

## Integration with Other Tools

### Use in Your Code

```python
from interactive_qa import get_context, get_question
from langchain_groq_agent import LangChainGroqQAAgent, ComprehensionTask

# Your custom logic
agent = LangChainGroqQAAgent()
context = get_context()
question = get_question()

task = ComprehensionTask(
    question=question,
    context=context,
    question_type="factual"
)

result = agent.answer_question(task)
print(result['answer'])
```

### Automate with Scripts

```python
# batch_qa.py
contexts = ["Context 1", "Context 2", "Context 3"]
questions = ["Q1?", "Q2?", "Q3?"]

for ctx, q in zip(contexts, questions):
    # Run interactive_qa.py programmatically
    pass
```

---

## Summary

**Interactive Mode:**
```bash
python interactive_qa.py
```
→ Guided step-by-step process

**Quick Mode:**
```bash
python interactive_qa.py -c "context" -q "question"
```
→ Instant results

**Key Features:**
- ✅ User-friendly interface
- ✅ Example contexts provided
- ✅ Multiple question types
- ✅ Quality scoring
- ✅ Ultra-fast with Groq
- ✅ Command-line options

Start asking questions now! 🚀
