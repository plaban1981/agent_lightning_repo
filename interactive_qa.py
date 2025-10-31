"""
Interactive Comprehension Q&A Agent

Allows users to input their own context and questions.
Works with both Groq (fast) and OpenAI (high quality) models.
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
from datetime import datetime


def print_header():
    """Print welcome header."""
    print("\n" + "=" * 80)
    print("🤖 INTERACTIVE COMPREHENSION Q&A AGENT")
    print("=" * 80)
    print("""
Ask questions about any text content!

Features:
- Ultra-fast responses with Groq Llama 3.3 70B
- Multiple question types (factual, analytical, inferential)
- Quality scoring (0.0 to 1.0)
- Real-time trace visibility
    """)


def check_api_key():
    """Check if API key is available."""
    has_groq = bool(os.getenv("GROQ_API_KEY"))
    has_openai = bool(os.getenv("OPENAI_API_KEY"))

    if not has_groq and not has_openai:
        print("⚠️  No API key found!")
        print("\nTo use this agent:")
        print("1. Get FREE Groq API key: https://console.groq.com/")
        print("2. Add to .env file: GROQ_API_KEY=your_key_here")
        print("3. Run this script again")
        print("\nOr use OpenAI: OPENAI_API_KEY=your_key")
        sys.exit(1)

    return has_groq, has_openai


def get_multiline_input(prompt_text):
    """Get multi-line input from user."""
    print(prompt_text)
    print("(Press Enter twice when done, or type 'DONE' on a new line)")
    print("-" * 80)

    lines = []
    empty_line_count = 0

    while True:
        try:
            line = input()

            if line.strip().upper() == 'DONE':
                break

            if line.strip() == '':
                empty_line_count += 1
                if empty_line_count >= 2:
                    break
                lines.append(line)
            else:
                empty_line_count = 0
                lines.append(line)

        except EOFError:
            break

    return '\n'.join(lines).strip()


def get_context():
    """Get context from user."""
    print("\n" + "=" * 80)
    print("📄 STEP 1: Provide Context")
    print("=" * 80)

    print("\nChoose input method:")
    print("1. Type/paste text directly")
    print("2. Use example context")

    choice = input("\nYour choice (1 or 2): ").strip()

    if choice == "2":
        # Example contexts
        examples = {
            "1": """Agent Lightning is a training framework developed by Microsoft Research
designed to optimize AI agents through reinforcement learning and other advanced
algorithms. The framework supports training agents built with any framework including
LangChain, OpenAI Agent SDK, AutoGen, CrewAI, and Microsoft Agent Framework, requiring
ZERO CODE CHANGE. It includes algorithms like APO (Automatic Prompt Optimization) and
VERL (Reinforcement Learning) for optimizing agent performance.""",

            "2": """Groq provides ultra-fast LLM inference using custom LPU (Language Processing
Unit) chips. This architecture delivers speeds up to 10x faster than traditional GPU-based
solutions, enabling real-time AI applications with sub-100ms latency for large language
models. Groq supports popular models like Llama 3.3 70B and Mixtral, making it ideal for
production applications requiring high throughput and low latency.""",

            "3": """Python is a high-level, interpreted programming language known for its
clear syntax and readability. Created by Guido van Rossum and first released in 1991,
Python emphasizes code readability with significant whitespace. It supports multiple
programming paradigms including procedural, object-oriented, and functional programming.
Python has a comprehensive standard library and a vast ecosystem of third-party packages."""
        }

        print("\nExample contexts:")
        print("1. Agent Lightning Framework")
        print("2. Groq LLM Inference")
        print("3. Python Programming Language")

        example_choice = input("\nChoose example (1, 2, or 3): ").strip()
        context = examples.get(example_choice, examples["1"])
        print("\n✓ Using example context")

    else:
        context = get_multiline_input("\n📝 Enter your context text:")

    if not context:
        print("\n⚠️  Context cannot be empty. Using default example...")
        context = """Agent Lightning is a training framework by Microsoft Research for
optimizing AI agents through reinforcement learning."""

    print(f"\n✓ Context loaded ({len(context)} characters)")
    return context


def get_question():
    """Get question from user."""
    print("\n" + "=" * 80)
    print("❓ STEP 2: Ask Your Question")
    print("=" * 80)

    question = input("\n📝 Enter your question: ").strip()

    if not question:
        question = "What is the main topic of this text?"
        print(f"⚠️  Using default question: {question}")

    return question


def get_question_type():
    """Get question type from user."""
    print("\n" + "=" * 80)
    print("🎯 STEP 3: Choose Question Type")
    print("=" * 80)

    print("""
Question Types:

1. FACTUAL (Default)
   → Direct facts from the text
   → Example: "Who developed Agent Lightning?"

2. ANALYTICAL
   → Requires reasoning and analysis
   → Example: "How does Agent Lightning work?"

3. INFERENTIAL
   → Make inferences based on context
   → Example: "Why might this be useful?"
    """)

    choice = input("Choose type (1, 2, or 3) [default: 1]: ").strip()

    type_map = {
        "1": "factual",
        "2": "analytical",
        "3": "inferential",
        "": "factual"
    }

    question_type = type_map.get(choice, "factual")
    print(f"\n✓ Using {question_type.upper()} question type")
    return question_type


def get_reference_answer():
    """Optionally get reference answer for scoring."""
    print("\n" + "=" * 80)
    print("📊 STEP 4: Reference Answer (Optional)")
    print("=" * 80)

    print("\nProvide expected answer for quality scoring?")
    choice = input("(y/n) [default: n]: ").strip().lower()

    if choice == 'y':
        reference = input("\n📝 Enter expected answer: ").strip()
        if reference:
            print(f"\n✓ Reference answer set")
            return reference

    print("\n✓ Skipping reference answer")
    return None


def display_result(result, show_traces=False):
    """Display the result nicely."""
    print("\n" + "=" * 80)
    print("✨ ANSWER")
    print("=" * 80)

    print(f"\n{result['answer']}")

    print("\n" + "=" * 80)
    print("📊 METADATA")
    print("=" * 80)

    print(f"""
Task ID:       {result['task_id']}
Question Type: {result['question_type']}
Model Used:    {result['model']}
Quality Score: {result['reward']:.3f} / 1.000

Score Breakdown:
- 0.0 - 0.3: Poor answer
- 0.3 - 0.6: Fair answer
- 0.6 - 0.8: Good answer
- 0.8 - 1.0: Excellent answer
    """)


def run_interactive_session():
    """Run interactive Q&A session."""
    print_header()

    # Check API keys
    has_groq, has_openai = check_api_key()

    if has_groq:
        print("✓ Using Groq Llama 3.3 70B (Ultra-fast inference)")
        model_name = "Groq Llama 3.3 70B Versatile"
    elif has_openai:
        print("✓ Using OpenAI GPT-4 (High quality)")
        model_name = "OpenAI GPT-4"
    else:
        return

    # Initialize agent
    print("\n🔄 Initializing agent...")
    try:
        if has_groq:
            agent = LangChainGroqQAAgent(
                temperature=0.7,
                enable_tracing=False  # Disable traces for cleaner output
            )
        else:
            # Fallback to basic implementation
            print("⚠️  OpenAI agent not yet implemented in interactive mode")
            return

        print("✓ Agent ready!\n")

    except Exception as e:
        print(f"\n❌ Error initializing agent: {e}")
        return

    # Main interaction loop
    while True:
        print("\n" + "=" * 80)
        print("🚀 NEW QUESTION")
        print("=" * 80)

        try:
            # Get inputs
            context = get_context()
            question = get_question()
            question_type = get_question_type()
            reference_answer = get_reference_answer()

            # Create task
            task = ComprehensionTask(
                task_id=f"interactive_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                question=question,
                context=context,
                reference_answer=reference_answer,
                question_type=question_type
            )

            # Process
            print("\n" + "=" * 80)
            print("🤔 PROCESSING...")
            print("=" * 80)
            print("\nAnalyzing your question with " + model_name + "...")

            result = agent.answer_question(task, verbose=False)

            # Display result
            display_result(result)

            # Ask to continue
            print("\n" + "=" * 80)
            print("❓ Ask another question?")
            continue_choice = input("\nContinue? (y/n) [default: y]: ").strip().lower()

            if continue_choice == 'n':
                print("\n" + "=" * 80)
                print("👋 Thanks for using Interactive Q&A Agent!")
                print("=" * 80)
                break

        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
            print("\n" + "=" * 80)
            print("👋 Thanks for using Interactive Q&A Agent!")
            print("=" * 80)
            break

        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("\nTry again? (y/n): ", end='')
            retry = input().strip().lower()
            if retry != 'y':
                break


def run_quick_mode():
    """Run in quick mode with command-line arguments."""
    import argparse

    parser = argparse.ArgumentParser(description='Interactive Q&A Agent')
    parser.add_argument('--context', '-c', type=str, help='Context text')
    parser.add_argument('--question', '-q', type=str, help='Question to ask')
    parser.add_argument('--type', '-t', choices=['factual', 'analytical', 'inferential'],
                        default='factual', help='Question type')
    parser.add_argument('--reference', '-r', type=str, help='Reference answer for scoring')

    args = parser.parse_args()

    if args.context and args.question:
        # Quick mode
        print("\n🚀 Quick Mode")

        has_groq, _ = check_api_key()
        if not has_groq:
            return

        agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=False)

        task = ComprehensionTask(
            task_id=f"quick_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            question=args.question,
            context=args.context,
            reference_answer=args.reference,
            question_type=args.type
        )

        print(f"\nQuestion: {args.question}")
        print("Processing...\n")

        result = agent.answer_question(task, verbose=False)
        display_result(result)
    else:
        # Interactive mode
        run_interactive_session()


if __name__ == "__main__":
    try:
        # Check if command-line arguments provided
        if len(sys.argv) > 1:
            run_quick_mode()
        else:
            run_interactive_session()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
