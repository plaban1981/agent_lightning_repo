"""
Comprehension Question-Answer Agent using Agent Lightning Framework

This implementation demonstrates:
1. Agent Lightning core concepts (rollouts, spans, tasks, rewards)
2. Prompt templates with optimization
3. Tool integration for content retrieval
4. Reward-based learning
5. Framework integration patterns
"""

import agentlightning as agl
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
import openai
from opentelemetry import trace
import re


# ============================================================================
# TASK DEFINITION
# ============================================================================

@dataclass
class ComprehensionTask:
    """Represents a question-answering task with context."""
    question: str
    context: str  # The content to comprehend
    reference_answer: Optional[str] = None  # For reward calculation
    question_type: str = "factual"  # factual, analytical, inferential
    task_id: str = ""


# ============================================================================
# PROMPT TEMPLATES
# ============================================================================

class QAPromptTemplates:
    """Collection of prompt templates for different question types."""

    @staticmethod
    def factual_qa() -> agl.PromptTemplate:
        """Template for factual questions."""
        return agl.PromptTemplate(
            name="factual_qa_prompt",
            template="""You are a precise question-answering assistant.

Context: {context}

Question: {question}

Instructions:
{instructions}

Answer the question based ONLY on the provided context. If the answer cannot be found in the context, say "The answer is not available in the provided context."

Answer:""",
            variables={
                "instructions": "Provide a direct, factual answer. Include relevant details but stay concise."
            }
        )

    @staticmethod
    def analytical_qa() -> agl.PromptTemplate:
        """Template for analytical/reasoning questions."""
        return agl.PromptTemplate(
            name="analytical_qa_prompt",
            template="""You are an analytical question-answering assistant.

Context: {context}

Question: {question}

Instructions:
{instructions}

Analyze the context and provide a well-reasoned answer.

Answer:""",
            variables={
                "instructions": "Break down the question, identify key concepts, and provide a logical analysis based on the context."
            }
        )

    @staticmethod
    def inferential_qa() -> agl.PromptTemplate:
        """Template for questions requiring inference."""
        return agl.PromptTemplate(
            name="inferential_qa_prompt",
            template="""You are an insightful question-answering assistant.

Context: {context}

Question: {question}

Instructions:
{instructions}

Make reasonable inferences based on the provided context.

Answer:""",
            variables={
                "instructions": "Draw logical inferences from the context. Explain your reasoning clearly."
            }
        )


# ============================================================================
# TOOLS - Content Retrieval and Processing
# ============================================================================

class ContentTools:
    """Tools for content retrieval and processing."""

    @staticmethod
    @agl.tool(name="search_content")
    def search_content(query: str, content: str, top_k: int = 3) -> List[str]:
        """
        Search for relevant passages in content.

        Args:
            query: Search query
            content: Full content to search
            top_k: Number of top results to return

        Returns:
            List of relevant text passages
        """
        with trace.get_tracer(__name__).start_as_current_span("search_content") as span:
            span.set_attribute("query", query)
            span.set_attribute("content_length", len(content))

            # Simple keyword-based search (can be enhanced with embeddings)
            sentences = re.split(r'[.!?]\s+', content)
            query_terms = set(query.lower().split())

            # Score each sentence based on query term overlap
            scored_sentences = []
            for sentence in sentences:
                sentence_terms = set(sentence.lower().split())
                overlap = len(query_terms & sentence_terms)
                if overlap > 0:
                    scored_sentences.append((overlap, sentence))

            # Return top-k
            scored_sentences.sort(reverse=True, key=lambda x: x[0])
            results = [sent for _, sent in scored_sentences[:top_k]]

            span.set_attribute("results_count", len(results))
            return results

    @staticmethod
    @agl.tool(name="extract_keywords")
    def extract_keywords(text: str) -> List[str]:
        """
        Extract key terms from text.

        Args:
            text: Input text

        Returns:
            List of keywords
        """
        with trace.get_tracer(__name__).start_as_current_span("extract_keywords") as span:
            # Simple keyword extraction (can be enhanced with NLP)
            words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
            keywords = list(set(words))[:10]

            span.set_attribute("keywords_count", len(keywords))
            return keywords

    @staticmethod
    @agl.tool(name="chunk_content")
    def chunk_content(content: str, chunk_size: int = 500) -> List[str]:
        """
        Split content into manageable chunks.

        Args:
            content: Full content
            chunk_size: Approximate size of each chunk

        Returns:
            List of content chunks
        """
        with trace.get_tracer(__name__).start_as_current_span("chunk_content") as span:
            words = content.split()
            chunks = []
            current_chunk = []
            current_size = 0

            for word in words:
                current_chunk.append(word)
                current_size += len(word) + 1

                if current_size >= chunk_size:
                    chunks.append(' '.join(current_chunk))
                    current_chunk = []
                    current_size = 0

            if current_chunk:
                chunks.append(' '.join(current_chunk))

            span.set_attribute("chunks_count", len(chunks))
            return chunks


# ============================================================================
# REWARD FUNCTION
# ============================================================================

class QARewardCalculator:
    """Calculate rewards for Q&A agent performance."""

    @staticmethod
    @agl.reward
    def calculate_answer_quality(
        answer: str,
        reference_answer: Optional[str],
        question: str,
        context: str
    ) -> float:
        """
        Calculate reward based on answer quality.

        Reward components:
        1. Relevance to question (0.0-0.4)
        2. Grounding in context (0.0-0.3)
        3. Similarity to reference answer if available (0.0-0.3)

        Returns:
            Reward score between 0.0 and 1.0
        """
        with trace.get_tracer(__name__).start_as_current_span("calculate_reward") as span:
            total_reward = 0.0

            # 1. Relevance to question
            question_terms = set(question.lower().split())
            answer_terms = set(answer.lower().split())
            relevance = len(question_terms & answer_terms) / max(len(question_terms), 1)
            relevance_reward = min(relevance * 0.8, 0.4)
            total_reward += relevance_reward
            span.set_attribute("relevance_reward", relevance_reward)

            # 2. Grounding in context
            context_terms = set(context.lower().split())
            grounding = len(answer_terms & context_terms) / max(len(answer_terms), 1)
            grounding_reward = min(grounding * 0.6, 0.3)
            total_reward += grounding_reward
            span.set_attribute("grounding_reward", grounding_reward)

            # 3. Similarity to reference answer (if available)
            if reference_answer:
                ref_terms = set(reference_answer.lower().split())
                similarity = len(answer_terms & ref_terms) / max(len(ref_terms), 1)
                similarity_reward = min(similarity, 0.3)
                total_reward += similarity_reward
                span.set_attribute("similarity_reward", similarity_reward)

            # Penalize "not available" responses
            if "not available" in answer.lower() or "cannot be found" in answer.lower():
                total_reward *= 0.5

            span.set_attribute("total_reward", total_reward)
            return total_reward


# ============================================================================
# MAIN AGENT - Using @rollout decorator
# ============================================================================

@agl.rollout
def comprehension_qa_agent(
    task: ComprehensionTask,
    prompt_template: agl.PromptTemplate,
    client: openai.OpenAI,
    tools: Optional[List[Any]] = None
) -> float:
    """
    Main Q&A agent that processes comprehension questions.

    This is the core agent function decorated with @rollout.
    It executes one complete cycle and returns a reward.

    Args:
        task: The comprehension task to solve
        prompt_template: The prompt template to use (optimized by APO)
        client: OpenAI client for LLM calls
        tools: Optional tools for content processing

    Returns:
        Reward score (0.0 to 1.0)
    """
    with trace.get_tracer(__name__).start_as_current_span("qa_agent_rollout") as span:
        span.set_attribute("task_id", task.task_id)
        span.set_attribute("question_type", task.question_type)

        # Step 1: Use tools to enhance context (optional)
        enhanced_context = task.context
        if tools:
            # Search for relevant passages
            relevant_passages = ContentTools.search_content(
                query=task.question,
                content=task.context,
                top_k=3
            )
            enhanced_context = "\n\n".join(relevant_passages) if relevant_passages else task.context

        # Step 2: Format prompt
        formatted_prompt = prompt_template.render(
            context=enhanced_context,
            question=task.question
        )

        # Step 3: Call LLM
        with trace.get_tracer(__name__).start_as_current_span("llm_call") as llm_span:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful question-answering assistant."},
                    {"role": "user", "content": formatted_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )

            answer = response.choices[0].message.content
            llm_span.set_attribute("answer_length", len(answer))

        # Step 4: Calculate reward
        reward = QARewardCalculator.calculate_answer_quality(
            answer=answer,
            reference_answer=task.reference_answer,
            question=task.question,
            context=task.context
        )

        span.set_attribute("final_reward", reward)
        span.set_attribute("answer", answer)

        return reward


# ============================================================================
# FRAMEWORK INTEGRATION ADAPTER
# ============================================================================

class FrameworkAdapter:
    """
    Adapter to integrate prompts, tools, and rewards from other frameworks
    into Agent Lightning.
    """

    @staticmethod
    def from_langchain(langchain_prompt) -> agl.PromptTemplate:
        """Convert LangChain prompt to Agent Lightning PromptTemplate."""
        return agl.PromptTemplate(
            name=getattr(langchain_prompt, 'name', 'imported_prompt'),
            template=langchain_prompt.template,
            variables=langchain_prompt.input_variables
        )

    @staticmethod
    def from_autogen(autogen_tool) -> Any:
        """Wrap AutoGen tool for Agent Lightning."""
        @agl.tool(name=autogen_tool.name)
        def wrapped_tool(*args, **kwargs):
            return autogen_tool.run(*args, **kwargs)
        return wrapped_tool

    @staticmethod
    def from_crewai(crewai_agent_config: Dict) -> Dict[str, Any]:
        """
        Extract prompts, tools, and goals from CrewAI agent configuration.

        Args:
            crewai_agent_config: CrewAI agent configuration dict

        Returns:
            Dict with extracted components
        """
        return {
            'prompts': [
                agl.PromptTemplate(
                    name=f"crewai_{key}",
                    template=value,
                    variables={}
                )
                for key, value in crewai_agent_config.get('prompts', {}).items()
            ],
            'tools': crewai_agent_config.get('tools', []),
            'goal': crewai_agent_config.get('goal', ''),
            'backstory': crewai_agent_config.get('backstory', '')
        }

    @staticmethod
    def generic_reward_adapter(custom_reward_fn) -> Any:
        """Wrap any custom reward function with @agl.reward."""
        @agl.reward
        def adapted_reward(*args, **kwargs):
            score = custom_reward_fn(*args, **kwargs)
            # Normalize to 0.0-1.0 range
            return max(0.0, min(1.0, float(score)))
        return adapted_reward


# ============================================================================
# TRAINING CONFIGURATION
# ============================================================================

class QAAgentTrainer:
    """Manages training of the Q&A agent."""

    def __init__(self, openai_client: openai.OpenAI):
        self.client = openai_client
        self.algorithm = None
        self.trainer = None

    def setup_apo_training(self):
        """Setup Automatic Prompt Optimization training."""
        self.algorithm = agl.APO(
            self.client,
            critique_model="gpt-4",
            rewrite_model="gpt-4"
        )

        self.trainer = agl.Trainer(
            algorithm=self.algorithm,
            n_runners=8,  # Parallel execution
            initial_resources={
                "prompt_template": QAPromptTemplates.factual_qa()
            },
            adapter=agl.TraceToMessages()
        )

    def setup_verl_training(self):
        """Setup VERL (Reinforcement Learning) training."""
        self.algorithm = agl.VERL(
            policy_model="gpt-4",
            value_model="gpt-3.5-turbo",
            learning_rate=1e-5
        )

        self.trainer = agl.Trainer(
            algorithm=self.algorithm,
            n_runners=16,
            initial_resources={
                "prompt_template": QAPromptTemplates.factual_qa()
            }
        )

    def train(self, train_dataset: List[ComprehensionTask], val_dataset: List[ComprehensionTask]):
        """
        Train the agent on comprehension tasks.

        Args:
            train_dataset: Training tasks
            val_dataset: Validation tasks
        """
        if not self.trainer:
            self.setup_apo_training()

        self.trainer.fit(
            agent=comprehension_qa_agent,
            train_dataset=train_dataset,
            val_dataset=val_dataset,
            max_epochs=10
        )


# ============================================================================
# DEBUGGING UTILITIES
# ============================================================================

class QAAgentDebugger:
    """Debugging utilities following Agent Lightning best practices."""

    @staticmethod
    def test_with_runner(task: ComprehensionTask, prompt_template: agl.PromptTemplate):
        """Test agent with isolated runner."""
        store = agl.InMemoryLightningStore()
        runner = agl.LitAgentRunner(store=store)

        # Execute single step
        result = runner.step(
            agent=comprehension_qa_agent,
            task=task,
            resources={"prompt_template": prompt_template}
        )

        # Inspect results
        rollouts = store.query_rollouts()
        spans = store.query_spans()

        return {
            'result': result,
            'rollouts': rollouts,
            'spans': spans
        }

    @staticmethod
    def with_hooks():
        """Create hooks for observability."""
        class QAHook(agl.Hook):
            def on_trace_start(self, trace):
                print(f"[TRACE START] {trace.name}")

            def on_trace_end(self, trace):
                print(f"[TRACE END] {trace.name} - Duration: {trace.duration}")

            def on_rollout_start(self, rollout):
                print(f"[ROLLOUT START] Task: {rollout.task}")

            def on_rollout_end(self, rollout):
                print(f"[ROLLOUT END] Reward: {rollout.reward}")

        return QAHook()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Initialize OpenAI client
    client = openai.OpenAI(api_key="your-api-key")

    # Create sample tasks
    sample_task = ComprehensionTask(
        task_id="task_001",
        question="What is Agent Lightning?",
        context="""
        Agent Lightning is a training framework developed by Microsoft Research
        designed to optimize AI agents through reinforcement learning and other
        advanced algorithms. The framework supports training agents built with
        any framework including LangChain, OpenAI Agent SDK, AutoGen, CrewAI,
        and Microsoft Agent Framework, requiring ZERO CODE CHANGE.
        """,
        reference_answer="Agent Lightning is a training framework by Microsoft Research for optimizing AI agents through reinforcement learning.",
        question_type="factual"
    )

    # Test with debugger
    print("Testing agent with isolated runner...")
    debug_results = QAAgentDebugger.test_with_runner(
        task=sample_task,
        prompt_template=QAPromptTemplates.factual_qa()
    )
    print(f"Rollouts: {len(debug_results['rollouts'])}")
    print(f"Spans: {len(debug_results['spans'])}")

    # Setup and train
    print("\nSetting up training...")
    trainer_manager = QAAgentTrainer(client)

    # Create datasets
    train_dataset = [sample_task]  # Add more tasks
    val_dataset = [sample_task]  # Add more tasks

    # Train with APO
    print("Training with Automatic Prompt Optimization...")
    trainer_manager.train(train_dataset, val_dataset)

    print("\nTraining complete!")
