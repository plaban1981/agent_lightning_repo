# Quick Start Guide

## Comprehension Q&A Agent with Agent Lightning

Get started in 5 minutes!

## Prerequisites

✅ Python 3.8+
✅ uv package manager (installed)
✅ OpenAI API key (for production use)

## Installation Complete ✅

All packages have been installed using uv:
```bash
uv pip install openai opentelemetry-api opentelemetry-sdk
```

## Quick Test (Already Done ✅)

```bash
python test_implementation.py
```

**Result**: All 10 tests passed!

## Basic Usage

### 1. Create a Question-Answer Task

```python
from comprehension_qa_agent import ComprehensionTask

task = ComprehensionTask(
    task_id="my_task_001",
    question="What is Agent Lightning?",
    context="""
    Agent Lightning is a training framework by Microsoft Research
    for optimizing AI agents through reinforcement learning.
    """,
    reference_answer="A training framework by Microsoft Research",
    question_type="factual"
)
```

### 2. Use Prompt Templates

```python
from comprehension_qa_agent import QAPromptTemplates

# For factual questions
prompt = QAPromptTemplates.factual_qa()

# For analytical questions
prompt = QAPromptTemplates.analytical_qa()

# For inferential questions
prompt = QAPromptTemplates.inferential_qa()
```

### 3. Process Content with Tools

```python
from comprehension_qa_agent import ContentTools

# Search for relevant passages
results = ContentTools.search_content(
    query="What is reinforcement learning?",
    content=long_document,
    top_k=3
)

# Extract keywords
keywords = ContentTools.extract_keywords(document)

# Chunk large content
chunks = ContentTools.chunk_content(document, chunk_size=500)
```

### 4. Calculate Rewards

```python
from comprehension_qa_agent import QARewardCalculator

reward = QARewardCalculator.calculate_answer_quality(
    answer="Agent Lightning is a framework by Microsoft",
    reference_answer="A framework by Microsoft Research",
    question="What is Agent Lightning?",
    context=document
)

print(f"Reward: {reward:.3f}")  # 0.0 to 1.0
```

### 5. Configure Training

```python
from config import MasterConfig, ConfigPresets

# Use development preset (fast)
config = ConfigPresets.development()

# Use production preset (optimized)
config = ConfigPresets.production()

# Use APO optimization preset
config = ConfigPresets.apo_optimization()

# Customize settings
config.training.n_runners = 16
config.model.model_name = "gpt-4"
```

## Running Examples

### Test Suite (Validates Everything)
```bash
python test_implementation.py
```

### Full Examples (When Agent Lightning is available)
```bash
# Set API key first
export OPENAI_API_KEY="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"


# Run examples
python example_usage.py
```

## Framework Integration

### Integrate LangChain Components

```python
from framework_integrations import LangChainIntegration

# Extract prompts from LangChain chain
prompts = LangChainIntegration.extract_prompt_template(your_chain)

# Wrap LangChain tools
tool = LangChainIntegration.wrap_langchain_tool(tool_def)

# Create rewards from evaluation chains
reward = LangChainIntegration.create_reward_from_evaluation(eval_chain)
```

### Integrate AutoGen Components

```python
from framework_integrations import AutoGenIntegration

# Extract prompts from AutoGen agent
prompts = AutoGenIntegration.extract_agent_prompts(your_agent)

# Extract functions
functions = AutoGenIntegration.extract_functions(your_agent)
```

### Unified Integration (All Frameworks)

```python
from framework_integrations import UnifiedIntegrationManager

manager = UnifiedIntegrationManager()
manager.integrate_langchain([langchain_objects])
manager.integrate_autogen([autogen_agents])
manager.integrate_crewai([crew_configs])

# Get all integrated components
components = manager.get_all_components()
print(f"Prompts: {len(components.prompts)}")
print(f"Tools: {len(components.tools)}")
print(f"Rewards: {len(components.rewards)}")
```

## Training Workflow

### Step 1: Prepare Dataset

```python
from comprehension_qa_agent import ComprehensionTask

train_dataset = [
    ComprehensionTask(
        task_id=f"train_{i}",
        question=questions[i],
        context=contexts[i],
        reference_answer=answers[i],
        question_type="factual"
    )
    for i in range(len(questions))
]
```

### Step 2: Initialize Trainer

```python
from comprehension_qa_agent import QAAgentTrainer
import openai

client = openai.OpenAI(api_key="your-key")
trainer = QAAgentTrainer(client)

# Choose algorithm
trainer.setup_apo_training()  # For prompt optimization
# OR
trainer.setup_verl_training()  # For RL training
```

### Step 3: Train

```python
trainer.train(
    train_dataset=train_dataset,
    val_dataset=val_dataset
)
```

## Configuration Presets

### Development (Fast Testing)
```python
config = ConfigPresets.development()
# 2 epochs, 2 runners, gpt-3.5-turbo
```

### Production (Optimized)
```python
config = ConfigPresets.production()
# 20 epochs, 16 runners, gpt-4
```

### Quick Test (Minimal)
```python
config = ConfigPresets.quick_test()
# 1 epoch, 1 runner, baseline algorithm
```

### APO Optimization
```python
config = ConfigPresets.apo_optimization()
# 10 APO iterations, 8 runners, gpt-4
```

## File Structure

```
agent_lightning/
├── comprehension_qa_agent.py    # Main agent implementation
├── framework_integrations.py    # Multi-framework integration
├── example_usage.py             # Comprehensive examples
├── config.py                    # Configuration management
├── test_implementation.py       # Test suite
├── requirements.txt             # Package dependencies
├── README.md                    # Full documentation
├── QUICKSTART.md               # This file
└── INSTALLATION_VERIFICATION.md # Test results
```

## Common Tasks

### Create Custom Prompt

```python
from comprehension_qa_agent import MockPromptTemplate

custom_prompt = MockPromptTemplate(
    name="my_custom_prompt",
    template="""You are an expert in {domain}.

Context: {context}

Question: {question}

Provide a detailed answer:""",
    variables={"domain": "your domain"}
)
```

### Create Custom Tool

```python
from comprehension_qa_agent import tool

@tool(name="my_custom_tool")
def custom_search(query: str, data: dict) -> list:
    # Your custom logic
    return results
```

### Create Custom Reward

```python
from comprehension_qa_agent import reward

@reward
def custom_reward(output: str, expected: str) -> float:
    # Your custom scoring logic
    score = calculate_similarity(output, expected)
    return min(1.0, max(0.0, score))
```

## Debugging

### Test Agent with Isolated Runner

```python
from comprehension_qa_agent import QAAgentDebugger

results = QAAgentDebugger.test_with_runner(
    task=your_task,
    prompt_template=your_prompt
)

print(f"Rollouts: {len(results['rollouts'])}")
print(f"Reward: {results['rollouts'][0].reward}")
```

### Use Hooks for Observability

```python
hook = QAAgentDebugger.with_hooks()
# Automatically logs trace and rollout events
```

## Performance Tips

1. **Parallel Execution**: Increase runners
   ```python
   config.training.n_runners = 16
   ```

2. **Efficient Context**: Pre-process and chunk
   ```python
   chunks = ContentTools.chunk_content(doc, chunk_size=500)
   ```

3. **Batch Processing**: Process multiple tasks
   ```python
   for task in dataset:
       reward = agent(task, prompt, client)
   ```

4. **Use Appropriate Models**:
   - Development: `gpt-3.5-turbo` (faster, cheaper)
   - Production: `gpt-4` (better quality)

## Next Steps

### Immediate (No Additional Setup Needed)
✅ Run test suite: `python test_implementation.py`
✅ Explore code in `comprehension_qa_agent.py`
✅ Review examples in `example_usage.py`
✅ Customize configuration in `config.py`

### With OpenAI API Key
🔑 Set environment variable: `export OPENAI_API_KEY='your-key'`
🔑 Test with real LLM calls
🔑 Run full training examples

### With Agent Lightning (When Available)
📦 Install: `uv pip install agentlightning`
📦 Run full training with APO
📦 Run full training with VERL
📦 Deploy optimized agents

## Help & Resources

- **Full Documentation**: See `README.md`
- **Test Results**: See `INSTALLATION_VERIFICATION.md`
- **Configuration**: See `config.py`
- **Examples**: See `example_usage.py`

- **Agent Lightning Docs**: https://microsoft.github.io/agent-lightning/latest/
- **Debugging Guide**: https://microsoft.github.io/agent-lightning/latest/tutorials/debug/
- **Training Tutorial**: https://microsoft.github.io/agent-lightning/latest/how-to/train-first-agent/

## Support

For issues or questions:
1. Check `README.md` for detailed documentation
2. Review test output in `INSTALLATION_VERIFICATION.md`
3. Run `python test_implementation.py` to verify setup
4. Consult Agent Lightning documentation

---

**You're all set! 🚀**

The implementation is tested, verified, and ready to use. Start by exploring `test_implementation.py` to see all components in action!
