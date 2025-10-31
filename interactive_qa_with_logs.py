"""
Interactive Comprehension Q&A Agent with JSON Trace Logging

Saves all traces to JSON files for analysis.
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

# UTF-8 encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# OpenTelemetry imports for trace logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult, BatchSpanProcessor
from opentelemetry.sdk.resources import Resource

from langchain_groq_agent import (
    LangChainGroqQAAgent,
    ComprehensionTask,
    GroqConfig
)


# ============================================================================
# JSON FILE EXPORTER
# ============================================================================

class JSONFileSpanExporter(SpanExporter):
    """Export spans to JSON file."""

    def __init__(self, file_path: str):
        """
        Initialize JSON file exporter.

        Args:
            file_path: Path to JSON file
        """
        self.file_path = file_path

        # Create directory if it doesn't exist
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        # Create new file with timestamp
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')

        print(f"📁 Trace logs will be saved to: {file_path}")

    def export(self, spans) -> SpanExportResult:
        """Export spans to JSON file."""
        try:
            traces = []

            for span in spans:
                trace_data = {
                    'session_id': self.session_id,
                    'timestamp': datetime.now().isoformat(),
                    'trace_info': {
                        'name': span.name,
                        'trace_id': format(span.context.trace_id, '032x'),
                        'span_id': format(span.context.span_id, '016x'),
                        'parent_id': format(span.parent.span_id, '016x') if span.parent else None,
                    },
                    'timing': {
                        'start_time': str(span.start_time),
                        'end_time': str(span.end_time),
                        'duration_ns': span.end_time - span.start_time if span.end_time else 0,
                        'duration_ms': (span.end_time - span.start_time) / 1_000_000 if span.end_time else 0,
                    },
                    'attributes': dict(span.attributes) if span.attributes else {},
                    'status': {
                        'status_code': str(span.status.status_code),
                        'description': span.status.description
                    },
                    'events': [
                        {
                            'name': event.name,
                            'timestamp': str(event.timestamp),
                            'attributes': dict(event.attributes) if event.attributes else {}
                        }
                        for event in span.events
                    ] if span.events else []
                }
                traces.append(trace_data)

            # Append to file (one JSON object per line - JSONL format)
            with open(self.file_path, 'a', encoding='utf-8') as f:
                for trace in traces:
                    f.write(json.dumps(trace, indent=None) + '\n')

            return SpanExportResult.SUCCESS

        except Exception as e:
            print(f"Error exporting traces: {e}")
            return SpanExportResult.FAILURE

    def shutdown(self):
        """Shutdown exporter."""
        pass


# ============================================================================
# PRETTY JSON FILE EXPORTER (More readable)
# ============================================================================

class PrettyJSONFileExporter(SpanExporter):
    """Export spans to pretty-printed JSON file."""

    def __init__(self, file_path: str):
        """
        Initialize pretty JSON file exporter.

        Args:
            file_path: Path to JSON file
        """
        self.file_path = file_path
        self.traces = []
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Create directory
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        print(f"📁 Pretty trace logs will be saved to: {file_path}")

    def export(self, spans) -> SpanExportResult:
        """Export spans to pretty JSON file."""
        try:
            for span in spans:
                trace_data = {
                    'session_id': self.session_id,
                    'timestamp': datetime.now().isoformat(),
                    'trace_info': {
                        'name': span.name,
                        'trace_id': format(span.context.trace_id, '032x'),
                        'span_id': format(span.context.span_id, '016x'),
                        'parent_id': format(span.parent.span_id, '016x') if span.parent else None,
                    },
                    'timing': {
                        'start_time': str(span.start_time),
                        'end_time': str(span.end_time),
                        'duration_ms': round((span.end_time - span.start_time) / 1_000_000, 2) if span.end_time else 0,
                    },
                    'attributes': dict(span.attributes) if span.attributes else {},
                    'status': str(span.status.status_code)
                }
                self.traces.append(trace_data)

            # Write all traces with pretty formatting
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'session_id': self.session_id,
                    'created_at': datetime.now().isoformat(),
                    'total_traces': len(self.traces),
                    'traces': self.traces
                }, f, indent=2, ensure_ascii=False)

            return SpanExportResult.SUCCESS

        except Exception as e:
            print(f"Error exporting traces: {e}")
            return SpanExportResult.FAILURE

    def shutdown(self):
        """Shutdown exporter."""
        pass


# ============================================================================
# ENHANCED AGENT WITH LOGGING
# ============================================================================

class InteractiveQAAgentWithLogs:
    """Interactive Q&A agent with JSON trace logging."""

    def __init__(self, log_format='jsonl'):
        """
        Initialize agent with logging.

        Args:
            log_format: 'jsonl' (one line per trace) or 'pretty' (formatted JSON)
        """
        self.log_format = log_format
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Create logs directory
        self.logs_dir = Path('./trace_logs')
        self.logs_dir.mkdir(exist_ok=True)

        # Setup file paths
        if log_format == 'jsonl':
            self.log_file = self.logs_dir / f'traces_{self.session_id}.jsonl'
            self.exporter = JSONFileSpanExporter(str(self.log_file))
        else:
            self.log_file = self.logs_dir / f'traces_{self.session_id}.json'
            self.exporter = PrettyJSONFileExporter(str(self.log_file))

        # Setup OpenTelemetry with file export
        self.setup_tracing()

        # Initialize agent
        self.agent = LangChainGroqQAAgent(
            temperature=0.7,
            enable_tracing=False  # We handle tracing ourselves
        )

        print(f"✓ Agent initialized with {log_format.upper()} logging")
        print(f"✓ Session ID: {self.session_id}")

    def setup_tracing(self):
        """Setup OpenTelemetry tracing with file export."""
        resource = Resource.create({
            "service.name": "interactive-qa-agent",
            "session.id": self.session_id
        })

        provider = TracerProvider(resource=resource)
        processor = BatchSpanProcessor(self.exporter)
        provider.add_span_processor(processor)
        trace.set_tracer_provider(provider)

        self.tracer = trace.get_tracer(__name__)

    def ask_question(self, context: str, question: str,
                     question_type: str = 'factual',
                     reference_answer: str = None) -> dict:
        """
        Ask a question with tracing.

        Args:
            context: Context text
            question: Question to ask
            question_type: Type of question
            reference_answer: Expected answer (optional)

        Returns:
            Result dictionary with answer and metadata
        """
        with self.tracer.start_as_current_span("interactive_qa_session") as session_span:
            session_span.set_attribute("session_id", self.session_id)
            session_span.set_attribute("question", question)
            session_span.set_attribute("question_type", question_type)
            session_span.set_attribute("context_length", len(context))

            # Create task
            task = ComprehensionTask(
                task_id=f"interactive_{self.session_id}_{datetime.now().strftime('%H%M%S')}",
                question=question,
                context=context,
                reference_answer=reference_answer,
                question_type=question_type
            )

            # Process with nested span
            with self.tracer.start_as_current_span("process_question") as process_span:
                result = self.agent.answer_question(task, verbose=False)

                process_span.set_attribute("answer", result['answer'])
                process_span.set_attribute("reward", result['reward'])
                process_span.set_attribute("model", result['model'])

            session_span.set_attribute("final_reward", result['reward'])

            return result

    def get_log_file_path(self) -> str:
        """Get the path to the log file."""
        return str(self.log_file)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def print_header():
    """Print welcome header."""
    print("\n" + "=" * 80)
    print("🤖 INTERACTIVE Q&A AGENT WITH JSON TRACE LOGGING")
    print("=" * 80)
    print("""
Ask questions and save all traces to JSON files!

Features:
- Ultra-fast responses with Groq Llama 3.3 70B
- Automatic trace logging to JSON files
- Two formats: JSONL (compact) or Pretty JSON (readable)
- Session-based file organization
    """)


def check_api_key():
    """Check if API key is available."""
    has_groq = bool(os.getenv("GROQ_API_KEY"))

    if not has_groq:
        print("⚠️  GROQ_API_KEY not found!")
        print("\nTo use this agent:")
        print("1. Get FREE Groq API key: https://console.groq.com/")
        print("2. Add to .env file: GROQ_API_KEY=your_key_here")
        print("3. Run this script again")
        sys.exit(1)

    return has_groq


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


def display_result(result):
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
    """)


# ============================================================================
# MAIN INTERACTIVE FUNCTION
# ============================================================================

def run_interactive():
    """Run interactive session with logging."""
    print_header()
    check_api_key()

    # Choose log format
    print("\n" + "=" * 80)
    print("📝 CHOOSE LOG FORMAT")
    print("=" * 80)
    print("""
1. JSONL (Compact - one trace per line)
   → Best for: Large datasets, log analysis tools
   → File: traces_YYYYMMDD_HHMMSS.jsonl

2. Pretty JSON (Formatted - human-readable)
   → Best for: Reading traces, debugging
   → File: traces_YYYYMMDD_HHMMSS.json
    """)

    format_choice = input("Choose format (1 or 2) [default: 1]: ").strip()
    log_format = 'jsonl' if format_choice != '2' else 'pretty'

    # Initialize agent with logging
    print("\n🔄 Initializing agent with trace logging...")
    agent = InteractiveQAAgentWithLogs(log_format=log_format)

    print(f"\n✓ Traces will be saved to: {agent.get_log_file_path()}")

    # Main interaction loop
    question_count = 0

    while True:
        print("\n" + "=" * 80)
        print(f"🚀 QUESTION #{question_count + 1}")
        print("=" * 80)

        try:
            # Get context
            print("\n📄 Context:")
            print("1. Use example")
            print("2. Type your own")

            ctx_choice = input("\nChoice (1 or 2): ").strip()

            if ctx_choice == "1":
                examples = {
                    "1": "Agent Lightning is a training framework by Microsoft Research for optimizing AI agents.",
                    "2": "Groq provides ultra-fast LLM inference using custom LPU chips.",
                    "3": "Python is a high-level programming language known for readability."
                }
                print("\n1. Agent Lightning")
                print("2. Groq LLM")
                print("3. Python")
                ex_choice = input("\nExample (1-3): ").strip()
                context = examples.get(ex_choice, examples["1"])
            else:
                context = get_multiline_input("\nEnter context:")

            # Get question
            question = input("\n❓ Enter your question: ").strip()
            if not question:
                question = "What is this about?"

            # Get question type
            print("\n🎯 Question Type:")
            print("1. Factual")
            print("2. Analytical")
            print("3. Inferential")

            type_choice = input("\nChoice (1-3) [default: 1]: ").strip()
            type_map = {"1": "factual", "2": "analytical", "3": "inferential", "": "factual"}
            question_type = type_map.get(type_choice, "factual")

            # Process
            print("\n🤔 Processing...")
            result = agent.ask_question(
                context=context,
                question=question,
                question_type=question_type
            )

            # Display
            display_result(result)
            question_count += 1

            print(f"\n✅ Trace logged to: {agent.get_log_file_path()}")

            # Continue?
            cont = input("\n❓ Ask another question? (y/n) [default: y]: ").strip().lower()
            if cont == 'n':
                break

        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            break

    # Summary
    print("\n" + "=" * 80)
    print("📊 SESSION SUMMARY")
    print("=" * 80)
    print(f"""
Total Questions: {question_count}
Session ID:      {agent.session_id}
Log File:        {agent.get_log_file_path()}
Format:          {log_format.upper()}

To view traces:
- Open file: {agent.get_log_file_path()}
- Or use: python view_trace_logs.py {agent.session_id}
    """)
    print("=" * 80)
    print("👋 Thanks for using Interactive Q&A Agent!")
    print("=" * 80)


# ============================================================================
# QUICK MODE
# ============================================================================

def run_quick_mode():
    """Run in quick mode with command-line arguments."""
    import argparse

    parser = argparse.ArgumentParser(description='Interactive Q&A with Trace Logging')
    parser.add_argument('--context', '-c', type=str, required=True, help='Context text')
    parser.add_argument('--question', '-q', type=str, required=True, help='Question')
    parser.add_argument('--type', '-t', choices=['factual', 'analytical', 'inferential'],
                        default='factual', help='Question type')
    parser.add_argument('--format', '-f', choices=['jsonl', 'pretty'],
                        default='jsonl', help='Log format')

    args = parser.parse_args()

    check_api_key()

    print("\n🚀 Quick Mode with Trace Logging\n")

    # Initialize agent
    agent = InteractiveQAAgentWithLogs(log_format=args.format)

    # Process
    print(f"Question: {args.question}")
    print("Processing...\n")

    result = agent.ask_question(
        context=args.context,
        question=args.question,
        question_type=args.type
    )

    # Display
    display_result(result)

    print(f"\n✅ Trace saved to: {agent.get_log_file_path()}")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            run_quick_mode()
        else:
            run_interactive()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
