"""
Trace Log Viewer - View and analyze JSON trace logs
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# UTF-8 encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')


def list_trace_files():
    """List all available trace log files."""
    trace_dir = Path('./trace_logs')

    if not trace_dir.exists():
        print("❌ No trace_logs directory found")
        print("\nRun interactive_qa_with_logs.py first to generate traces")
        return []

    json_files = list(trace_dir.glob('traces_*.json'))
    jsonl_files = list(trace_dir.glob('traces_*.jsonl'))

    all_files = sorted(json_files + jsonl_files, key=lambda x: x.stat().st_mtime, reverse=True)

    if not all_files:
        print("❌ No trace files found in ./trace_logs/")
        return []

    print("\n" + "=" * 80)
    print("📁 AVAILABLE TRACE FILES")
    print("=" * 80 + "\n")

    for idx, file in enumerate(all_files, 1):
        file_size = file.stat().st_size
        modified = datetime.fromtimestamp(file.stat().st_mtime)
        print(f"{idx}. {file.name}")
        print(f"   Size: {file_size:,} bytes | Modified: {modified.strftime('%Y-%m-%d %H:%M:%S')}")

    return all_files


def read_jsonl_traces(file_path):
    """Read JSONL format traces."""
    traces = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                traces.append(json.loads(line))
    return traces


def read_pretty_json_traces(file_path):
    """Read pretty JSON format traces."""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get('traces', [])


def display_trace_summary(traces):
    """Display summary of traces."""
    print("\n" + "=" * 80)
    print("📊 TRACE SUMMARY")
    print("=" * 80)

    print(f"\nTotal Traces: {len(traces)}")

    if not traces:
        return

    # Get session info
    if traces:
        first_trace = traces[0]
        print(f"Session ID: {first_trace.get('session_id', 'N/A')}")
        print(f"First Trace: {first_trace.get('timestamp', 'N/A')}")
        print(f"Last Trace: {traces[-1].get('timestamp', 'N/A')}")

    # Count by trace name
    trace_names = {}
    for trace in traces:
        name = trace.get('trace_info', {}).get('name', 'unknown')
        trace_names[name] = trace_names.get(name, 0) + 1

    print("\nTrace Types:")
    for name, count in sorted(trace_names.items()):
        print(f"  - {name}: {count}")

    # Total duration
    total_duration = sum(
        trace.get('timing', {}).get('duration_ms', 0)
        for trace in traces
    )
    print(f"\nTotal Duration: {total_duration:.2f}ms")


def display_trace_details(traces, trace_index=None):
    """Display detailed information about traces."""
    print("\n" + "=" * 80)
    print("📋 TRACE DETAILS")
    print("=" * 80)

    if trace_index is not None:
        # Show specific trace
        if 0 <= trace_index < len(traces):
            traces_to_show = [traces[trace_index]]
        else:
            print(f"❌ Invalid trace index: {trace_index}")
            return
    else:
        # Show all traces
        traces_to_show = traces

    for idx, trace in enumerate(traces_to_show, start=0 if trace_index is None else trace_index):
        print(f"\n{'─' * 80}")
        print(f"TRACE #{idx + 1}")
        print(f"{'─' * 80}")

        # Basic info
        trace_info = trace.get('trace_info', {})
        print(f"\nOperation: {trace_info.get('name', 'N/A')}")
        print(f"Trace ID: {trace_info.get('trace_id', 'N/A')}")
        print(f"Span ID: {trace_info.get('span_id', 'N/A')}")

        # Timing
        timing = trace.get('timing', {})
        print(f"\nTiming:")
        print(f"  Start: {timing.get('start_time', 'N/A')}")
        print(f"  End: {timing.get('end_time', 'N/A')}")
        print(f"  Duration: {timing.get('duration_ms', 0):.2f}ms")

        # Attributes
        attributes = trace.get('attributes', {})
        if attributes:
            print(f"\nAttributes:")
            for key, value in sorted(attributes.items()):
                # Truncate long values
                if isinstance(value, str) and len(value) > 100:
                    value = value[:97] + "..."
                print(f"  {key}: {value}")

        # Status
        status = trace.get('status', {})
        if isinstance(status, dict):
            print(f"\nStatus: {status.get('status_code', 'N/A')}")
        else:
            print(f"\nStatus: {status}")


def display_qa_traces(traces):
    """Display Q&A specific information."""
    print("\n" + "=" * 80)
    print("💬 Q&A SESSION DETAILS")
    print("=" * 80)

    qa_sessions = []

    for trace in traces:
        name = trace.get('trace_info', {}).get('name', '')
        if name == 'interactive_qa_session':
            attrs = trace.get('attributes', {})
            qa_sessions.append({
                'question': attrs.get('question', 'N/A'),
                'question_type': attrs.get('question_type', 'N/A'),
                'context_length': attrs.get('context_length', 0),
                'reward': attrs.get('final_reward', 'N/A'),
                'duration': trace.get('timing', {}).get('duration_ms', 0)
            })

    if not qa_sessions:
        print("\n❌ No Q&A sessions found in traces")
        return

    for idx, session in enumerate(qa_sessions, 1):
        print(f"\n{'─' * 80}")
        print(f"SESSION #{idx}")
        print(f"{'─' * 80}")
        print(f"\nQuestion: {session['question']}")
        print(f"Type: {session['question_type']}")
        print(f"Context Length: {session['context_length']} characters")
        print(f"Quality Score: {session['reward']}")
        print(f"Duration: {session['duration']:.2f}ms")


def export_to_csv(traces, output_file):
    """Export traces to CSV."""
    import csv

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)

        # Header
        writer.writerow([
            'Trace #', 'Operation', 'Duration (ms)',
            'Question', 'Question Type', 'Reward', 'Status'
        ])

        # Data
        for idx, trace in enumerate(traces, 1):
            trace_info = trace.get('trace_info', {})
            timing = trace.get('timing', {})
            attrs = trace.get('attributes', {})

            writer.writerow([
                idx,
                trace_info.get('name', ''),
                timing.get('duration_ms', 0),
                attrs.get('question', ''),
                attrs.get('question_type', ''),
                attrs.get('final_reward', ''),
                trace.get('status', '')
            ])

    print(f"\n✅ Exported to: {output_file}")


def main():
    """Main function."""
    print("\n" + "=" * 80)
    print("🔍 TRACE LOG VIEWER")
    print("=" * 80)

    # List files
    files = list_trace_files()

    if not files:
        return

    # Select file
    print("\n" + "=" * 80)
    print("📂 SELECT FILE TO VIEW")
    print("=" * 80)

    if len(sys.argv) > 1:
        # File specified in command line
        session_id = sys.argv[1]
        matching_files = [f for f in files if session_id in f.name]

        if matching_files:
            selected_file = matching_files[0]
        else:
            print(f"\n❌ No file found with session ID: {session_id}")
            return
    else:
        # Interactive selection
        choice = input(f"\nEnter file number (1-{len(files)}) [default: 1]: ").strip()

        try:
            file_idx = int(choice) - 1 if choice else 0
            if 0 <= file_idx < len(files):
                selected_file = files[file_idx]
            else:
                print(f"❌ Invalid choice. Using file 1.")
                selected_file = files[0]
        except ValueError:
            print(f"❌ Invalid input. Using file 1.")
            selected_file = files[0]

    print(f"\n✓ Selected: {selected_file.name}")

    # Read traces
    print("\n🔄 Reading traces...")

    try:
        if selected_file.suffix == '.jsonl':
            traces = read_jsonl_traces(selected_file)
        else:
            traces = read_pretty_json_traces(selected_file)

        print(f"✓ Loaded {len(traces)} traces")

    except Exception as e:
        print(f"\n❌ Error reading file: {e}")
        return

    # Display options
    while True:
        print("\n" + "=" * 80)
        print("📊 VIEW OPTIONS")
        print("=" * 80)
        print("""
1. Show Summary
2. Show All Trace Details
3. Show Specific Trace
4. Show Q&A Sessions
5. Export to CSV
6. Exit
        """)

        choice = input("Choose option (1-6): ").strip()

        if choice == '1':
            display_trace_summary(traces)

        elif choice == '2':
            display_trace_details(traces)

        elif choice == '3':
            trace_num = input(f"Enter trace number (1-{len(traces)}): ").strip()
            try:
                trace_idx = int(trace_num) - 1
                display_trace_details(traces, trace_idx)
            except ValueError:
                print("❌ Invalid trace number")

        elif choice == '4':
            display_qa_traces(traces)

        elif choice == '5':
            csv_file = f"traces_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            export_to_csv(traces, csv_file)

        elif choice == '6':
            break

        else:
            print("❌ Invalid choice")

    print("\n" + "=" * 80)
    print("👋 Thanks for using Trace Log Viewer!")
    print("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
