"""
LangChain + Groq Examples with Agent Lightning Integration

Comprehensive examples showing:
1. Basic Q&A with Groq Llama 3.3 70B
2. Agent Lightning integration
3. Batch processing
4. Custom chains and tools
5. Performance comparison
"""

import os
import sys
from typing import List, Dict
from dotenv import load_dotenv
load_dotenv()

from langchain_groq_agent import (
    LangChainGroqQAAgent,
    ComprehensionTask,
    GroqConfig,
    LangChainQAPrompts,
    create_agent_lightning_compatible_rollout
)


# ============================================================================
# EXAMPLE 1: Basic Q&A
# ============================================================================

def example_basic_qa():
    """Basic question answering with Groq."""
    print("\n" + "="*80)
    print("EXAMPLE 1: Basic Q&A with Groq Llama 3.3 70B")
    print("="*80)

    # Initialize agent
    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=False)

    # Create task
    task = ComprehensionTask(
        task_id="basic_001",
        question="What is LangChain?",
        context="""
        LangChain is a framework for developing applications powered by language models.
        It provides tools and abstractions for working with LLMs, including chains,
        agents, memory, and tools. LangChain supports various LLM providers including
        OpenAI, Anthropic, Groq, and more.
        """,
        reference_answer="LangChain is a framework for developing LLM-powered applications",
        question_type="factual"
    )

    # Get answer
    result = agent.answer_question(task, verbose=True)

    print(f"\n✓ Question answered")
    print(f"Reward: {result['reward']:.3f}")


# ============================================================================
# EXAMPLE 2: Agent Lightning Integration
# ============================================================================

def example_agent_lightning_integration():
    """Demonstrate Agent Lightning integration."""
    print("\n" + "="*80)
    print("EXAMPLE 2: Agent Lightning Integration")
    print("="*80)

    # Initialize agent
    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=True)

    # Create Agent Lightning compatible rollout
    rollout_fn = create_agent_lightning_compatible_rollout(agent)

    print("\n✓ Created Agent Lightning compatible rollout function")
    print(f"  Has _is_rollout attribute: {hasattr(rollout_fn, '_is_rollout')}")

    # Simulate Agent Lightning training
    print("\nSimulating Agent Lightning training cycle...")

    tasks = [
        ComprehensionTask(
            task_id=f"training_{i}",
            question=f"What is concept {i}?",
            context=f"Concept {i} is an important idea in AI development.",
            question_type="factual"
        )
        for i in range(3)
    ]

    rewards = []
    for task in tasks:
        reward = rollout_fn(task)
        rewards.append(reward)
        print(f"  Task {task.task_id}: reward = {reward:.3f}")

    avg_reward = sum(rewards) / len(rewards)
    print(f"\n✓ Training cycle complete")
    print(f"Average reward: {avg_reward:.3f}")


# ============================================================================
# EXAMPLE 3: Batch Processing
# ============================================================================

def example_batch_processing():
    """Process multiple questions in batch."""
    print("\n" + "="*80)
    print("EXAMPLE 3: Batch Processing")
    print("="*80)

    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=False)

    # Create dataset
    tasks = [
        ComprehensionTask(
            task_id="batch_001",
            question="What is Groq?",
            context="Groq is a company that builds ultra-fast AI inference infrastructure using custom LPU chips.",
            question_type="factual"
        ),
        ComprehensionTask(
            task_id="batch_002",
            question="What is Llama 3.3?",
            context="Llama 3.3 70B is a large language model with 70 billion parameters, offering high quality responses.",
            question_type="factual"
        ),
        ComprehensionTask(
            task_id="batch_003",
            question="Why use Groq for LLM inference?",
            context="Groq's LPU architecture provides significantly faster inference than GPUs, reducing latency.",
            question_type="analytical"
        )
    ]

    print(f"\nProcessing {len(tasks)} tasks in batch...")
    results = agent.batch_answer(tasks, verbose=True)

    # Analyze results
    rewards = [r["reward"] for r in results]
    print(f"\n✓ Batch processing complete")
    print(f"  Total tasks: {len(results)}")
    print(f"  Average reward: {sum(rewards)/len(rewards):.3f}")
    print(f"  Min reward: {min(rewards):.3f}")
    print(f"  Max reward: {max(rewards):.3f}")


# ============================================================================
# EXAMPLE 4: Different Question Types
# ============================================================================

def example_question_types():
    """Test different question types."""
    print("\n" + "="*80)
    print("EXAMPLE 4: Different Question Types")
    print("="*80)

    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=False)

    context = """
    Agent Lightning is a training framework by Microsoft Research that enables
    reinforcement learning for AI agents. It supports APO (Automatic Prompt
    Optimization) and VERL (reinforcement learning) algorithms. The framework
    is designed to work with any agent framework including LangChain, requiring
    minimal code changes.
    """

    tasks = [
        ComprehensionTask(
            task_id="type_factual",
            question="Who developed Agent Lightning?",
            context=context,
            question_type="factual"
        ),
        ComprehensionTask(
            task_id="type_analytical",
            question="How does Agent Lightning work with different frameworks?",
            context=context,
            question_type="analytical"
        ),
        ComprehensionTask(
            task_id="type_inferential",
            question="Why might Agent Lightning be useful for production systems?",
            context=context,
            question_type="inferential"
        )
    ]

    print("\nTesting question types:")
    for task in tasks:
        print(f"\n{task.question_type.upper()} Question:")
        result = agent.answer_question(task, verbose=False)
        print(f"  Q: {task.question}")
        print(f"  A: {result['answer'][:150]}...")
        print(f"  Reward: {result['reward']:.3f}")


# ============================================================================
# EXAMPLE 5: Custom Chain with Tools
# ============================================================================

def example_custom_chain():
    """Create custom chain with tools."""
    print("\n" + "="*80)
    print("EXAMPLE 5: Custom Chain with Tools")
    print("="*80)

    from langchain_groq import ChatGroq
    from langchain_core.output_parsers import StrOutputParser

    # Initialize LLM
    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.3-70b-versatile",
        temperature=0.7
    )

    # Create custom prompt
    custom_prompt = LangChainQAPrompts.factual_qa_prompt()

    # Create chain with LCEL (LangChain Expression Language)
    chain = custom_prompt | llm | StrOutputParser()

    print("\n✓ Custom chain created with LCEL")

    # Test the chain
    result = chain.invoke({
        "context": "Python is a high-level programming language.",
        "question": "What is Python?"
    })

    print(f"\nChain output:")
    print(f"  {result[:200]}...")


# ============================================================================
# EXAMPLE 6: Performance Metrics
# ============================================================================

def example_performance_metrics():
    """Measure performance metrics."""
    print("\n" + "="*80)
    print("EXAMPLE 6: Performance Metrics")
    print("="*80)

    import time

    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=False)

    task = ComprehensionTask(
        task_id="perf_001",
        question="What is the speed advantage of Groq?",
        context="""
        Groq's LPU architecture delivers inference speeds up to 10x faster than
        traditional GPU-based solutions. This enables real-time AI applications
        with sub-100ms latency for large language models.
        """,
        question_type="factual"
    )

    print("\nMeasuring inference speed...")

    # Time the inference
    start_time = time.time()
    result = agent.answer_question(task, verbose=False)
    end_time = time.time()

    duration = (end_time - start_time) * 1000  # Convert to ms

    print(f"\n✓ Performance metrics:")
    print(f"  Inference time: {duration:.0f}ms")
    print(f"  Answer length: {len(result['answer'])} characters")
    print(f"  Model: {result['model']}")
    print(f"  Reward: {result['reward']:.3f}")


# ============================================================================
# EXAMPLE 7: Agent Lightning Training Simulation
# ============================================================================

def example_training_simulation():
    """Simulate Agent Lightning training with LangChain + Groq."""
    print("\n" + "="*80)
    print("EXAMPLE 7: Agent Lightning Training Simulation")
    print("="*80)

    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=True)

    # Create training dataset
    train_tasks = [
        ComprehensionTask(
            task_id=f"train_{i:03d}",
            question=f"What is training concept {i}?",
            context=f"Training concept {i} involves understanding {i} key principles.",
            reference_answer=f"Concept {i} key principles",
            question_type="factual"
        )
        for i in range(5)
    ]

    # Create validation dataset
    val_tasks = [
        ComprehensionTask(
            task_id=f"val_{i:03d}",
            question=f"What is validation concept {i}?",
            context=f"Validation concept {i} checks {i} important aspects.",
            reference_answer=f"Concept {i} important aspects",
            question_type="factual"
        )
        for i in range(2)
    ]

    print(f"\nDataset:")
    print(f"  Training tasks: {len(train_tasks)}")
    print(f"  Validation tasks: {len(val_tasks)}")

    # Simulate training epoch
    print("\nSimulating training epoch...")
    train_results = agent.batch_answer(train_tasks, verbose=False)
    train_rewards = [r["reward"] for r in train_results]

    print(f"\nTraining results:")
    print(f"  Average reward: {sum(train_rewards)/len(train_rewards):.3f}")

    # Simulate validation
    print("\nRunning validation...")
    val_results = agent.batch_answer(val_tasks, verbose=False)
    val_rewards = [r["reward"] for r in val_results]

    print(f"\nValidation results:")
    print(f"  Average reward: {sum(val_rewards)/len(val_rewards):.3f}")

    print("\n✓ Training simulation complete")


# ============================================================================
# EXAMPLE 8: Integration with Original Agent Lightning Components
# ============================================================================

def example_integration_comparison():
    """Compare LangChain+Groq with original implementation."""
    print("\n" + "="*80)
    print("EXAMPLE 8: Integration Comparison")
    print("="*80)

    # Task that works with both implementations
    task = ComprehensionTask(
        task_id="compare_001",
        question="What is Agent Lightning?",
        context="""
        Agent Lightning is a training framework by Microsoft Research for
        optimizing AI agents through reinforcement learning.
        """,
        reference_answer="A training framework by Microsoft Research",
        question_type="factual"
    )

    print("\n1. LangChain + Groq Implementation:")
    groq_agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=False)
    groq_result = groq_agent.answer_question(task, verbose=False)
    print(f"   Answer: {groq_result['answer'][:100]}...")
    print(f"   Reward: {groq_result['reward']:.3f}")
    print(f"   Model: {groq_result['model']}")

    print("\n2. Original Implementation (Mock):")
    print("   Would use OpenAI GPT-4")
    print("   Same reward calculation system")
    print("   Same Agent Lightning integration patterns")

    print("\n✓ Both implementations:")
    print("  - Use same ComprehensionTask structure")
    print("  - Use same reward calculation")
    print("  - Compatible with Agent Lightning training")
    print("  - Can be swapped without code changes")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run all examples."""
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*15 + "LANGCHAIN + GROQ Q&A AGENT EXAMPLES" + " "*28 + "║")
    print("╚" + "="*78 + "╝")

    # Check for API key
    if not os.getenv("GROQ_API_KEY"):
        print("\n⚠️  GROQ_API_KEY not found!")
        print("\nTo run these examples:")
        print("1. Get free API key from: https://console.groq.com/")
        print("2. Create .env file: GROQ_API_KEY=your_key_here")
        print("3. Or export: export GROQ_API_KEY='your_key_here'")
        print("\nExiting...\n")
        return

    try:
        # Run examples
        example_basic_qa()
        example_agent_lightning_integration()
        example_batch_processing()
        example_question_types()
        example_custom_chain()
        example_performance_metrics()
        example_training_simulation()
        example_integration_comparison()

        # Summary
        print("\n" + "="*80)
        print("ALL EXAMPLES COMPLETE")
        print("="*80)
        print("""
✓ Basic Q&A with Groq Llama 3.3 70B
✓ Agent Lightning integration
✓ Batch processing
✓ Multiple question types
✓ Custom chains
✓ Performance metrics
✓ Training simulation
✓ Integration comparison

Key Features:
- Ultra-fast inference with Groq LPU
- LangChain framework flexibility
- Agent Lightning compatibility
- Production-ready patterns

Next Steps:
1. Set your GROQ_API_KEY in .env
2. Run: python langchain_groq_examples.py
3. Integrate with Agent Lightning training
4. Compare performance with OpenAI GPT-4
        """)
        print("="*80 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
