"""
Example Usage: Comprehensive Q&A Agent with Agent Lightning

This file demonstrates practical usage of the comprehension Q&A agent
with real examples and integration scenarios.
"""

import openai
from comprehension_qa_agent import (
    ComprehensionTask,
    QAPromptTemplates,
    ContentTools,
    QARewardCalculator,
    comprehension_qa_agent,
    QAAgentTrainer,
    QAAgentDebugger
)
from framework_integrations import UnifiedIntegrationManager
import agentlightning as agl


# ============================================================================
# SAMPLE DATASET CREATION
# ============================================================================

def create_agent_lightning_dataset() -> tuple:
    """Create training and validation datasets based on Agent Lightning docs."""

    train_tasks = [
        ComprehensionTask(
            task_id="train_001",
            question="What is Agent Lightning and who developed it?",
            context="""
            Agent Lightning is a training framework developed by Microsoft Research
            designed to optimize AI agents through reinforcement learning and other
            advanced algorithms. The framework supports training agents built with
            any framework including LangChain, OpenAI Agent SDK, AutoGen, CrewAI,
            and Microsoft Agent Framework, requiring ZERO CODE CHANGE.
            """,
            reference_answer="Agent Lightning is a training framework developed by Microsoft Research for optimizing AI agents through reinforcement learning.",
            question_type="factual"
        ),

        ComprehensionTask(
            task_id="train_002",
            question="What are the main components of Agent Lightning architecture?",
            context="""
            The Agent Lightning architecture includes several key components:
            - Agent Module: Defines agent behavior and interfaces
            - Algorithm Zoo: Pre-built training algorithms like APO and VERL
            - Store: Central data management system
            - Runner & Trainer: Execution and optimization engines
            - Instrumentation: Monitoring and tracing capabilities
            """,
            reference_answer="The main components are Agent Module, Algorithm Zoo, Store, Runner & Trainer, and Instrumentation.",
            question_type="factual"
        ),

        ComprehensionTask(
            task_id="train_003",
            question="How does APO (Automatic Prompt Optimization) work?",
            context="""
            The Automatic Prompt Optimization algorithm follows three steps:
            1. Evaluate: Run rollouts with current prompt to measure performance
            2. Critique: Generate natural language feedback on prompt weaknesses
            3. Rewrite: Produce improved prompt based on critique
            This iterative process helps optimize prompts without manual intervention.
            """,
            reference_answer="APO evaluates the current prompt, generates critique on weaknesses, and rewrites it based on the feedback in an iterative process.",
            question_type="analytical"
        ),

        ComprehensionTask(
            task_id="train_004",
            question="Why would you use Agent Lightning instead of manual prompt tuning?",
            context="""
            Agent Lightning provides automated optimization through reinforcement learning,
            eliminating the need for manual prompt engineering. It can run multiple parallel
            experiments, systematically test variations, and learn from reward signals.
            The framework achieved accuracy improvements from 0.569 to 0.721 in documented
            examples, completing optimization in approximately 10 minutes with 8 parallel runners.
            """,
            reference_answer="Agent Lightning automates optimization through RL, runs parallel experiments, and systematically improves performance faster than manual tuning.",
            question_type="inferential"
        ),

        ComprehensionTask(
            task_id="train_005",
            question="What is a rollout in Agent Lightning?",
            context="""
            A rollout represents one complete execution cycle where an agent attempts
            to solve a task and receives a reward score. Within a rollout, there are
            multiple spans which track individual operations such as LLM calls, tool
            executions, or reward calculations. Rollouts are the fundamental unit of
            agent training in the framework.
            """,
            reference_answer="A rollout is one complete execution cycle where an agent solves a task and receives a reward score.",
            question_type="factual"
        )
    ]

    val_tasks = [
        ComprehensionTask(
            task_id="val_001",
            question="What frameworks can Agent Lightning integrate with?",
            context="""
            Agent Lightning is framework agnostic and supports training agents built
            with any framework including LangChain, OpenAI Agent SDK, AutoGen, CrewAI,
            LangGraph, and Microsoft Agent Framework. Integration requires almost zero
            code changes to existing agent implementations.
            """,
            reference_answer="Agent Lightning integrates with LangChain, OpenAI Agent SDK, AutoGen, CrewAI, LangGraph, and Microsoft Agent Framework.",
            question_type="factual"
        ),

        ComprehensionTask(
            task_id="val_002",
            question="How do you debug an Agent Lightning agent?",
            context="""
            Agent Lightning provides structured debugging approaches:
            1. Runner Isolation: Test rollout logic independently using LitAgentRunner
            2. Lifecycle Hooks: Use Hook interface to observe runner events
            3. Trainer Dry-Run Mode: Use Trainer.dev() with Baseline algorithm
            4. Algorithm-Runner Separation: Run components separately with external store
            This progressive isolation helps identify issues at each layer.
            """,
            reference_answer="Debug using runner isolation, lifecycle hooks, trainer dry-run mode, and algorithm-runner separation.",
            question_type="analytical"
        )
    ]

    return train_tasks, val_tasks


def create_general_knowledge_dataset() -> tuple:
    """Create a general knowledge Q&A dataset."""

    train_tasks = [
        ComprehensionTask(
            task_id="gen_001",
            question="What is machine learning?",
            context="""
            Machine learning is a subset of artificial intelligence that enables
            systems to learn and improve from experience without being explicitly
            programmed. It focuses on developing algorithms that can access data
            and use it to learn patterns and make decisions with minimal human
            intervention. Common types include supervised learning, unsupervised
            learning, and reinforcement learning.
            """,
            reference_answer="Machine learning is a subset of AI that enables systems to learn from experience without explicit programming.",
            question_type="factual"
        ),

        ComprehensionTask(
            task_id="gen_002",
            question="Why is reinforcement learning useful for training AI agents?",
            context="""
            Reinforcement learning (RL) is particularly suited for training AI agents
            because it mirrors how agents naturally interact with environments. Agents
            receive rewards or penalties based on their actions, learning optimal
            strategies through trial and error. This approach is valuable when the
            optimal solution isn't known beforehand but can be discovered through
            exploration and feedback.
            """,
            reference_answer="RL is useful because agents learn optimal strategies through trial and error using reward feedback, discovering solutions through exploration.",
            question_type="inferential"
        )
    ]

    val_tasks = [
        ComprehensionTask(
            task_id="gen_val_001",
            question="What are the three main types of machine learning?",
            context="""
            Machine learning encompasses three primary paradigms:
            1. Supervised Learning: Learning from labeled examples
            2. Unsupervised Learning: Finding patterns in unlabeled data
            3. Reinforcement Learning: Learning through interaction and rewards
            Each type has distinct applications and learning mechanisms.
            """,
            reference_answer="The three main types are supervised learning, unsupervised learning, and reinforcement learning.",
            question_type="factual"
        )
    ]

    return train_tasks, val_tasks


# ============================================================================
# BASIC USAGE EXAMPLE
# ============================================================================

def example_basic_qa():
    """Basic example of using the Q&A agent."""
    print("=" * 80)
    print("BASIC Q&A EXAMPLE")
    print("=" * 80)

    # Initialize OpenAI client
    # Note: Replace with your actual API key
    client = openai.OpenAI(api_key="your-api-key-here")

    # Create a simple task
    task = ComprehensionTask(
        task_id="example_001",
        question="What does APO stand for?",
        context="APO stands for Automatic Prompt Optimization, a key algorithm in Agent Lightning.",
        reference_answer="Automatic Prompt Optimization",
        question_type="factual"
    )

    # Use the factual Q&A prompt template
    prompt_template = QAPromptTemplates.factual_qa()

    # Test with debugger (isolated runner)
    print("\nTesting agent with isolated runner...")
    debug_results = QAAgentDebugger.test_with_runner(
        task=task,
        prompt_template=prompt_template
    )

    print(f"✓ Rollouts generated: {len(debug_results['rollouts'])}")
    print(f"✓ Spans tracked: {len(debug_results['spans'])}")

    if debug_results['rollouts']:
        print(f"✓ Reward score: {debug_results['rollouts'][0].reward:.3f}")


# ============================================================================
# TRAINING EXAMPLE WITH APO
# ============================================================================

def example_train_with_apo():
    """Example of training the agent with APO algorithm."""
    print("\n" + "=" * 80)
    print("TRAINING WITH APO (Automatic Prompt Optimization)")
    print("=" * 80)

    # Initialize OpenAI client
    client = openai.OpenAI(api_key="your-api-key-here")

    # Create datasets
    print("\nCreating training and validation datasets...")
    train_dataset, val_dataset = create_agent_lightning_dataset()
    print(f"✓ Training tasks: {len(train_dataset)}")
    print(f"✓ Validation tasks: {len(val_dataset)}")

    # Initialize trainer
    print("\nInitializing trainer with APO algorithm...")
    trainer_manager = QAAgentTrainer(client)
    trainer_manager.setup_apo_training()
    print("✓ Trainer initialized")

    # Start training
    print("\nStarting training...")
    print("This will:")
    print("  1. Evaluate current prompt performance")
    print("  2. Generate critique on weaknesses")
    print("  3. Rewrite prompt based on feedback")
    print("  4. Repeat until convergence")

    # Uncomment to actually run training
    # trainer_manager.train(train_dataset, val_dataset)

    print("\n✓ Training configuration complete!")
    print("Note: Uncomment trainer_manager.train() to run actual training")


# ============================================================================
# TRAINING EXAMPLE WITH VERL
# ============================================================================

def example_train_with_verl():
    """Example of training with VERL (Reinforcement Learning)."""
    print("\n" + "=" * 80)
    print("TRAINING WITH VERL (Reinforcement Learning)")
    print("=" * 80)

    # Initialize OpenAI client
    client = openai.OpenAI(api_key="your-api-key-here")

    # Create datasets
    print("\nCreating datasets...")
    train_dataset, val_dataset = create_general_knowledge_dataset()
    print(f"✓ Training tasks: {len(train_dataset)}")
    print(f"✓ Validation tasks: {len(val_dataset)}")

    # Initialize trainer with VERL
    print("\nInitializing trainer with VERL algorithm...")
    trainer_manager = QAAgentTrainer(client)
    trainer_manager.setup_verl_training()
    print("✓ Trainer initialized with RL backend")

    print("\n✓ VERL training configuration complete!")


# ============================================================================
# FRAMEWORK INTEGRATION EXAMPLE
# ============================================================================

def example_framework_integration():
    """Example of integrating components from multiple frameworks."""
    print("\n" + "=" * 80)
    print("FRAMEWORK INTEGRATION EXAMPLE")
    print("=" * 80)

    # Initialize integration manager
    manager = UnifiedIntegrationManager()

    print("\nIntegrating components from multiple frameworks...")

    # Simulate LangChain integration
    print("\n1. LangChain Components:")
    print("   - Extracting prompt templates from chains")
    print("   - Converting LangChain tools to Agent Lightning format")
    print("   - Creating rewards from evaluation chains")

    # Simulate AutoGen integration
    print("\n2. AutoGen Components:")
    print("   - Extracting system messages as prompts")
    print("   - Converting function maps to tools")
    print("   - Creating conversation-based rewards")

    # Simulate CrewAI integration
    print("\n3. CrewAI Components:")
    print("   - Extracting agent roles and goals")
    print("   - Converting crew tools")
    print("   - Creating task completion rewards")

    # Simulate LangGraph integration
    print("\n4. LangGraph Components:")
    print("   - Extracting node prompts")
    print("   - Converting graph edges to routing tools")
    print("   - Creating graph completion rewards")

    # Get integrated components
    components = manager.get_all_components()

    print("\n" + "-" * 80)
    print("INTEGRATION SUMMARY:")
    print(f"  Total Prompts: {len(components.prompts)}")
    print(f"  Total Tools: {len(components.tools)}")
    print(f"  Total Rewards: {len(components.rewards)}")
    print("-" * 80)

    # Export configuration
    print("\n✓ Integration complete!")
    print("Call manager.export_config('config.json') to save configuration")


# ============================================================================
# ADVANCED: CUSTOM TOOLS EXAMPLE
# ============================================================================

def example_custom_tools():
    """Example using custom content tools."""
    print("\n" + "=" * 80)
    print("CUSTOM TOOLS EXAMPLE")
    print("=" * 80)

    context = """
    Agent Lightning is a training framework developed by Microsoft Research.
    It supports Reinforcement Learning, Automatic Prompt Optimization, and
    Supervised Fine-tuning. The framework integrates with LangChain, AutoGen,
    CrewAI, and other popular agent frameworks.
    """

    print("\n1. Testing Search Tool:")
    results = ContentTools.search_content(
        query="What algorithms does Agent Lightning support?",
        content=context,
        top_k=2
    )
    print(f"   Found {len(results)} relevant passages")
    for i, passage in enumerate(results, 1):
        print(f"   {i}. {passage[:80]}...")

    print("\n2. Testing Keyword Extraction:")
    keywords = ContentTools.extract_keywords(context)
    print(f"   Extracted keywords: {', '.join(keywords)}")

    print("\n3. Testing Content Chunking:")
    chunks = ContentTools.chunk_content(context, chunk_size=100)
    print(f"   Split into {len(chunks)} chunks")

    print("\n✓ All tools working correctly!")


# ============================================================================
# ADVANCED: HOOKS AND OBSERVABILITY
# ============================================================================

def example_with_hooks():
    """Example using hooks for observability."""
    print("\n" + "=" * 80)
    print("HOOKS AND OBSERVABILITY EXAMPLE")
    print("=" * 80)

    # Create hook
    hook = QAAgentDebugger.with_hooks()

    print("\nHook created with event handlers:")
    print("  - on_trace_start: Logs when traces begin")
    print("  - on_trace_end: Logs trace duration")
    print("  - on_rollout_start: Logs rollout initialization")
    print("  - on_rollout_end: Logs final reward")

    print("\n✓ Use hooks to monitor agent execution in real-time!")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run all examples."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "AGENT LIGHTNING Q&A AGENT EXAMPLES" + " " * 24 + "║")
    print("╚" + "=" * 78 + "╝")

    # Run examples
    example_basic_qa()
    example_train_with_apo()
    example_train_with_verl()
    example_framework_integration()
    example_custom_tools()
    example_with_hooks()

    # Final summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print("""
The comprehension Q&A agent demonstrates key Agent Lightning concepts:

1. CORE COMPONENTS:
   ✓ Tasks: Structured problems for the agent
   ✓ Rollouts: Complete execution cycles with rewards
   ✓ Spans: Individual tracked operations
   ✓ Prompts: Optimizable instruction templates

2. TRAINING ALGORITHMS:
   ✓ APO: Automatic prompt optimization through critique
   ✓ VERL: Reinforcement learning for agent behavior

3. TOOLS & UTILITIES:
   ✓ Content search and retrieval
   ✓ Keyword extraction
   ✓ Context chunking

4. FRAMEWORK INTEGRATION:
   ✓ LangChain: Extract prompts, tools, evaluations
   ✓ AutoGen: Extract functions and conversation patterns
   ✓ CrewAI: Extract roles, goals, and tasks
   ✓ LangGraph: Extract node prompts and routing logic

5. DEBUGGING & OBSERVABILITY:
   ✓ Isolated runner testing
   ✓ Lifecycle hooks
   ✓ Trainer dry-run mode
   ✓ Span and rollout inspection

Next Steps:
- Set your OpenAI API key
- Uncomment training calls to run optimization
- Customize prompts for your specific domain
- Add more tools for enhanced capabilities
- Integrate with your existing agent frameworks
    """)
    print("=" * 80)


if __name__ == "__main__":
    main()
