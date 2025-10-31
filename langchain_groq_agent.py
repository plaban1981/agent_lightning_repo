"""
LangChain + Groq Comprehension Q&A Agent

This implementation uses:
- LangChain for agent framework
- Groq's Llama 3.3 70B Versatile LLM
- Agent Lightning integration patterns
"""

import os
import sys
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import re

# Environment and API setup
from dotenv import load_dotenv
load_dotenv()

# LangChain imports
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.callbacks import BaseCallbackHandler

# Tool definition
class Tool:
    """Simple tool class for compatibility."""
    def __init__(self, name: str, func: callable, description: str):
        self.name = name
        self.func = func
        self.description = description

# OpenTelemetry for tracing (Agent Lightning compatible)
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.trace import Status, StatusCode


# ============================================================================
# CONFIGURATION
# ============================================================================

class GroqConfig:
    """Configuration for Groq LLM."""

    # Get API key from environment
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

    # Model configuration
    MODEL_NAME = "llama-3.3-70b-versatile"
    TEMPERATURE = 0.7
    MAX_TOKENS = 1024
    TOP_P = 1.0

    # Agent Lightning integration
    ENABLE_TRACING = True
    SERVICE_NAME = "langchain-groq-qa-agent"


# ============================================================================
# TASK DEFINITION (Agent Lightning compatible)
# ============================================================================

@dataclass
class ComprehensionTask:
    """Question-answering task compatible with Agent Lightning."""
    question: str
    context: str
    reference_answer: Optional[str] = None
    question_type: str = "factual"
    task_id: str = ""
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if not self.task_id:
            self.task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


# ============================================================================
# LANGCHAIN PROMPTS
# ============================================================================

class LangChainQAPrompts:
    """Prompt templates for LangChain Q&A agent."""

    @staticmethod
    def factual_qa_prompt() -> ChatPromptTemplate:
        """Factual question answering prompt."""
        return ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are a precise question-answering assistant.
Your task is to answer questions based ONLY on the provided context.
If the answer cannot be found in the context, say "The answer is not available in the provided context."
Provide direct, factual answers with relevant details but stay concise."""),
            ("human", """Context: {context}

Question: {question}

Answer:""")
        ])

    @staticmethod
    def analytical_qa_prompt() -> ChatPromptTemplate:
        """Analytical question answering prompt."""
        return ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an analytical question-answering assistant.
Break down the question, identify key concepts, and provide a well-reasoned answer based on the context.
Explain your reasoning clearly."""),
            ("human", """Context: {context}

Question: {question}

Provide your analytical answer:""")
        ])

    @staticmethod
    def inferential_qa_prompt() -> ChatPromptTemplate:
        """Inferential question answering prompt."""
        return ChatPromptTemplate.from_messages([
            SystemMessage(content="""You are an insightful question-answering assistant.
Make reasonable inferences based on the provided context.
Explain your reasoning and what you inferred from the context."""),
            ("human", """Context: {context}

Question: {question}

Provide your inference-based answer:""")
        ])


# ============================================================================
# LANGCHAIN TOOLS (Agent Lightning compatible)
# ============================================================================

class LangChainQATools:
    """Tools for the Q&A agent."""

    @staticmethod
    def create_search_tool() -> Tool:
        """Create content search tool."""
        def search_content(query: str) -> str:
            """Search for relevant information in the context."""
            # This would be called with context from the agent
            # For now, return a placeholder
            return f"Searching for: {query}"

        return Tool(
            name="search_content",
            func=search_content,
            description="Search for relevant passages in the provided context based on a query."
        )

    @staticmethod
    def create_keyword_tool() -> Tool:
        """Create keyword extraction tool."""
        def extract_keywords(text: str) -> str:
            """Extract key terms from text."""
            words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
            keywords = list(set(words))[:10]
            return f"Keywords: {', '.join(keywords)}"

        return Tool(
            name="extract_keywords",
            func=extract_keywords,
            description="Extract important keywords from the given text."
        )

    @staticmethod
    def create_summarize_tool() -> Tool:
        """Create text summarization tool."""
        def summarize_text(text: str) -> str:
            """Summarize text content."""
            # Simple summarization - take first 200 chars
            if len(text) <= 200:
                return text
            return text[:197] + "..."

        return Tool(
            name="summarize_content",
            func=summarize_text,
            description="Summarize long text content into key points."
        )


# ============================================================================
# GROQ LLM INITIALIZATION
# ============================================================================

def initialize_groq_llm(temperature: float = 0.7, max_tokens: int = 1024) -> ChatGroq:
    """
    Initialize Groq Llama 3.3 70B LLM.

    Args:
        temperature: Sampling temperature (0.0 to 2.0)
        max_tokens: Maximum tokens in response

    Returns:
        Initialized ChatGroq instance
    """
    if not GroqConfig.GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY not found in environment. "
            "Please set it in .env file or export GROQ_API_KEY='your-key'"
        )

    llm = ChatGroq(
        groq_api_key=GroqConfig.GROQ_API_KEY,
        model_name=GroqConfig.MODEL_NAME,
        temperature=temperature,
        max_tokens=max_tokens,
        top_p=GroqConfig.TOP_P,
    )

    return llm


# ============================================================================
# LANGCHAIN CALLBACK FOR TRACING (Agent Lightning Integration)
# ============================================================================

class AgentLightningCallback(BaseCallbackHandler):
    """Callback handler to integrate LangChain with Agent Lightning tracing."""

    def __init__(self, tracer):
        self.tracer = tracer
        self.current_span = None

    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs):
        """Called when LLM starts."""
        self.current_span = self.tracer.start_as_current_span("llm_call")
        self.current_span.__enter__()
        self.current_span.set_attribute("model", GroqConfig.MODEL_NAME)
        self.current_span.set_attribute("prompt", prompts[0] if prompts else "")

    def on_llm_end(self, response, **kwargs):
        """Called when LLM ends."""
        if self.current_span:
            output = str(response.generations[0][0].text)
            self.current_span.set_attribute("response", output)
            self.current_span.set_attribute("response_length", len(output))
            self.current_span.__exit__(None, None, None)

    def on_tool_start(self, serialized: Dict[str, Any], input_str: str, **kwargs):
        """Called when tool starts."""
        span = self.tracer.start_as_current_span(f"tool_{serialized.get('name', 'unknown')}")
        span.__enter__()
        span.set_attribute("input", input_str)

    def on_tool_end(self, output: str, **kwargs):
        """Called when tool ends."""
        # Span is automatically closed


# ============================================================================
# REWARD CALCULATOR (Agent Lightning compatible)
# ============================================================================

class GroqQARewardCalculator:
    """Calculate rewards for Q&A agent performance."""

    @staticmethod
    def calculate_reward(
        answer: str,
        reference_answer: Optional[str],
        question: str,
        context: str,
        tracer
    ) -> float:
        """
        Calculate reward score using Agent Lightning patterns.

        Args:
            answer: Generated answer
            reference_answer: Expected answer (if available)
            question: Original question
            context: Context provided
            tracer: OpenTelemetry tracer (can be None)

        Returns:
            Reward score between 0.0 and 1.0
        """
        # Start span if tracer available
        if tracer:
            span_context = tracer.start_as_current_span("calculate_reward")
            span = span_context.__enter__()
        else:
            span = None
            span_context = None

        try:
            total_reward = 0.0

            # 1. Relevance to question (0.0-0.4)
            question_terms = set(question.lower().split())
            answer_terms = set(answer.lower().split())
            relevance = len(question_terms & answer_terms) / max(len(question_terms), 1)
            relevance_reward = min(relevance * 0.8, 0.4)
            total_reward += relevance_reward
            if span:
                span.set_attribute("relevance_reward", relevance_reward)

            # 2. Grounding in context (0.0-0.3)
            context_terms = set(context.lower().split())
            grounding = len(answer_terms & context_terms) / max(len(answer_terms), 1)
            grounding_reward = min(grounding * 0.6, 0.3)
            total_reward += grounding_reward
            if span:
                span.set_attribute("grounding_reward", grounding_reward)

            # 3. Similarity to reference (0.0-0.3)
            if reference_answer:
                ref_terms = set(reference_answer.lower().split())
                similarity = len(answer_terms & ref_terms) / max(len(ref_terms), 1)
                similarity_reward = min(similarity, 0.3)
                total_reward += similarity_reward
                if span:
                    span.set_attribute("similarity_reward", similarity_reward)

            # Penalize "not available" responses
            if "not available" in answer.lower():
                total_reward *= 0.5

            if span:
                span.set_attribute("total_reward", total_reward)

            return total_reward
        finally:
            if span_context:
                span_context.__exit__(None, None, None)


# ============================================================================
# MAIN LANGCHAIN + GROQ Q&A AGENT
# ============================================================================

class LangChainGroqQAAgent:
    """Main Q&A agent using LangChain and Groq."""

    def __init__(self, temperature: float = 0.7, enable_tracing: bool = True):
        """
        Initialize the agent.

        Args:
            temperature: LLM temperature
            enable_tracing: Enable OpenTelemetry tracing
        """
        # Initialize LLM
        self.llm = initialize_groq_llm(temperature=temperature)

        # Initialize prompts
        self.prompts = {
            "factual": LangChainQAPrompts.factual_qa_prompt(),
            "analytical": LangChainQAPrompts.analytical_qa_prompt(),
            "inferential": LangChainQAPrompts.inferential_qa_prompt()
        }

        # Initialize tools
        self.tools = [
            LangChainQATools.create_search_tool(),
            LangChainQATools.create_keyword_tool(),
            LangChainQATools.create_summarize_tool()
        ]

        # Setup tracing
        if enable_tracing:
            self.tracer_provider = TracerProvider()
            processor = SimpleSpanProcessor(ConsoleSpanExporter())
            self.tracer_provider.add_span_processor(processor)
            trace.set_tracer_provider(self.tracer_provider)
            self.tracer = trace.get_tracer(__name__)
        else:
            self.tracer = None

        # Reward calculator
        self.reward_calculator = GroqQARewardCalculator()

    def answer_question(
        self,
        task: ComprehensionTask,
        verbose: bool = False
    ) -> Dict[str, Any]:
        """
        Answer a comprehension question using LangChain + Groq.

        Args:
            task: ComprehensionTask with question and context
            verbose: Print detailed output

        Returns:
            Dict with answer, reward, and metadata
        """
        if self.tracer:
            with self.tracer.start_as_current_span("qa_agent_rollout") as rollout_span:
                rollout_span.set_attribute("task_id", task.task_id)
                rollout_span.set_attribute("question", task.question)
                rollout_span.set_attribute("question_type", task.question_type)

                return self._execute_qa(task, rollout_span, verbose)
        else:
            return self._execute_qa(task, None, verbose)

    def _execute_qa(
        self,
        task: ComprehensionTask,
        span,
        verbose: bool
    ) -> Dict[str, Any]:
        """Internal method to execute Q&A."""
        # Select appropriate prompt based on question type
        prompt_template = self.prompts.get(task.question_type, self.prompts["factual"])

        # Create chain
        chain = prompt_template | self.llm | StrOutputParser()

        # Execute chain
        if verbose:
            print(f"\n{'='*80}")
            print(f"QUESTION: {task.question}")
            print(f"TYPE: {task.question_type}")
            print(f"{'='*80}\n")

        # Invoke LLM
        answer = chain.invoke({
            "context": task.context,
            "question": task.question
        })

        if verbose:
            print(f"ANSWER: {answer}\n")

        # Calculate reward
        reward = self.reward_calculator.calculate_reward(
            answer=answer,
            reference_answer=task.reference_answer,
            question=task.question,
            context=task.context,
            tracer=self.tracer if self.tracer else None
        ) if self.tracer else 0.0

        if span:
            span.set_attribute("answer", answer)
            span.set_attribute("reward", reward)
            span.set_status(Status(StatusCode.OK))

        return {
            "task_id": task.task_id,
            "question": task.question,
            "answer": answer,
            "reward": reward,
            "question_type": task.question_type,
            "model": GroqConfig.MODEL_NAME
        }

    def batch_answer(
        self,
        tasks: List[ComprehensionTask],
        verbose: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Answer multiple questions in batch.

        Args:
            tasks: List of ComprehensionTask
            verbose: Print detailed output

        Returns:
            List of results
        """
        results = []

        for i, task in enumerate(tasks, 1):
            if verbose:
                print(f"\n[{i}/{len(tasks)}] Processing task: {task.task_id}")

            result = self.answer_question(task, verbose=False)
            results.append(result)

            if verbose:
                print(f"Reward: {result['reward']:.3f}")

        return results


# ============================================================================
# INTEGRATION WITH AGENT LIGHTNING
# ============================================================================

def create_agent_lightning_compatible_rollout(agent: LangChainGroqQAAgent):
    """
    Create Agent Lightning @rollout compatible function.

    This wraps the LangChain agent to work with Agent Lightning training.
    """
    def rollout_function(
        task: ComprehensionTask,
        **kwargs
    ) -> float:
        """
        Agent Lightning compatible rollout function.

        Args:
            task: ComprehensionTask

        Returns:
            Reward score (0.0 to 1.0)
        """
        result = agent.answer_question(task, verbose=False)
        return result["reward"]

    # Mark as rollout (for Agent Lightning)
    rollout_function._is_rollout = True
    rollout_function._agent = agent

    return rollout_function


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("LANGCHAIN + GROQ Q&A AGENT")
    print("Model: Llama 3.3 70B Versatile")
    print("="*80)

    # Check for API key
    if not os.getenv("GROQ_API_KEY"):
        print("\n⚠️  GROQ_API_KEY not found!")
        print("\nTo use this agent:")
        print("1. Get API key from: https://console.groq.com/")
        print("2. Create .env file with: GROQ_API_KEY=your_key_here")
        print("3. Or export: export GROQ_API_KEY='your_key_here'")
        print("\nRunning in DEMO mode without actual LLM calls...\n")
        sys.exit(1)

    # Initialize agent
    print("\nInitializing LangChain + Groq agent...")
    agent = LangChainGroqQAAgent(temperature=0.7, enable_tracing=True)
    print("✓ Agent initialized")

    # Create test tasks
    tasks = [
        ComprehensionTask(
            task_id="groq_001",
            question="What is Agent Lightning?",
            context="""
            Agent Lightning is a training framework developed by Microsoft Research
            designed to optimize AI agents through reinforcement learning and other
            advanced algorithms. The framework supports training agents built with
            any framework including LangChain, OpenAI Agent SDK, AutoGen, CrewAI,
            and Microsoft Agent Framework, requiring ZERO CODE CHANGE.
            """,
            reference_answer="Agent Lightning is a training framework by Microsoft Research for optimizing AI agents",
            question_type="factual"
        ),
        ComprehensionTask(
            task_id="groq_002",
            question="How does APO work in Agent Lightning?",
            context="""
            The Automatic Prompt Optimization (APO) algorithm follows three steps:
            1. Evaluate: Run rollouts with current prompt to measure performance
            2. Critique: Generate natural language feedback on prompt weaknesses
            3. Rewrite: Produce improved prompt based on critique
            This iterative process helps optimize prompts without manual intervention.
            """,
            reference_answer="APO evaluates prompts, generates critiques, and rewrites them iteratively",
            question_type="analytical"
        ),
        ComprehensionTask(
            task_id="groq_003",
            question="What are the benefits of using Groq for LLM inference?",
            context="""
            Groq provides ultra-fast LLM inference through its custom LPU (Language Processing Unit)
            architecture. This results in significantly faster response times compared to traditional
            GPU-based inference, making it ideal for real-time applications and high-throughput
            use cases. Groq supports popular models like Llama and Mixtral.
            """,
            reference_answer="Groq offers fast inference through LPU architecture for real-time applications",
            question_type="inferential"
        )
    ]

    # Answer questions
    print(f"\nProcessing {len(tasks)} questions...\n")
    results = agent.batch_answer(tasks, verbose=True)

    # Summary
    print("\n" + "="*80)
    print("RESULTS SUMMARY")
    print("="*80)

    rewards = [r["reward"] for r in results]
    print(f"\nTotal tasks: {len(results)}")
    print(f"Average reward: {sum(rewards) / len(rewards):.3f}")
    print(f"Best reward: {max(rewards):.3f}")
    print(f"Worst reward: {min(rewards):.3f}")

    print("\nPer-Task Results:")
    for result in results:
        print(f"\n  {result['task_id']} ({result['question_type']}):")
        print(f"    Reward: {result['reward']:.3f}")
        print(f"    Answer: {result['answer'][:100]}...")

    print("\n" + "="*80)
    print("✓ LangChain + Groq agent execution complete!")
    print("="*80 + "\n")
