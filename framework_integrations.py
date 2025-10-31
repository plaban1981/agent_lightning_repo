"""
Framework Integration Module

This module demonstrates how to collect and integrate prompts, tools, and rewards
from various AI agent frameworks into Agent Lightning's training system.

Supported Frameworks:
- LangChain
- AutoGen
- CrewAI
- LangGraph
- Custom frameworks
"""

import agentlightning as agl
from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass
import json
import inspect


# ============================================================================
# LANGCHAIN INTEGRATION
# ============================================================================

class LangChainIntegration:
    """Integrate LangChain components into Agent Lightning."""

    @staticmethod
    def extract_prompt_template(langchain_chain) -> List[agl.PromptTemplate]:
        """
        Extract prompt templates from LangChain chain.

        Args:
            langchain_chain: LangChain chain object

        Returns:
            List of Agent Lightning PromptTemplates
        """
        prompts = []

        # Extract from chain attributes
        if hasattr(langchain_chain, 'prompt'):
            lc_prompt = langchain_chain.prompt
            prompts.append(agl.PromptTemplate(
                name=f"langchain_{getattr(lc_prompt, 'name', 'prompt')}",
                template=lc_prompt.template,
                variables={var: "" for var in lc_prompt.input_variables}
            ))

        # Extract from nested chains
        if hasattr(langchain_chain, 'chains'):
            for idx, chain in enumerate(langchain_chain.chains):
                if hasattr(chain, 'prompt'):
                    prompts.append(agl.PromptTemplate(
                        name=f"langchain_chain_{idx}_prompt",
                        template=chain.prompt.template,
                        variables={var: "" for var in chain.prompt.input_variables}
                    ))

        return prompts

    @staticmethod
    def extract_tools(langchain_agent) -> List[Dict[str, Any]]:
        """
        Extract tools from LangChain agent.

        Args:
            langchain_agent: LangChain agent with tools

        Returns:
            List of tool definitions
        """
        tools = []

        if hasattr(langchain_agent, 'tools'):
            for tool in langchain_agent.tools:
                tool_def = {
                    'name': tool.name,
                    'description': tool.description,
                    'function': tool.func,
                    'args_schema': getattr(tool, 'args_schema', None)
                }
                tools.append(tool_def)

        return tools

    @staticmethod
    def wrap_langchain_tool(tool_def: Dict[str, Any]):
        """
        Wrap LangChain tool for Agent Lightning.

        Args:
            tool_def: Tool definition dict

        Returns:
            Agent Lightning compatible tool
        """
        @agl.tool(name=tool_def['name'])
        def wrapped_tool(*args, **kwargs):
            return tool_def['function'](*args, **kwargs)

        wrapped_tool.__doc__ = tool_def['description']
        return wrapped_tool

    @staticmethod
    def create_reward_from_evaluation(langchain_eval_chain):
        """
        Create reward function from LangChain evaluation chain.

        Args:
            langchain_eval_chain: LangChain evaluation chain

        Returns:
            Agent Lightning reward function
        """
        @agl.reward
        def evaluation_reward(output: str, reference: str = None, **kwargs) -> float:
            eval_result = langchain_eval_chain.run(
                output=output,
                reference=reference,
                **kwargs
            )

            # Normalize score to 0-1 range
            if isinstance(eval_result, dict) and 'score' in eval_result:
                return max(0.0, min(1.0, float(eval_result['score'])))
            elif isinstance(eval_result, (int, float)):
                return max(0.0, min(1.0, float(eval_result)))
            else:
                return 0.5  # Default neutral score

        return evaluation_reward


# ============================================================================
# AUTOGEN INTEGRATION
# ============================================================================

class AutoGenIntegration:
    """Integrate AutoGen components into Agent Lightning."""

    @staticmethod
    def extract_agent_prompts(autogen_agent) -> List[agl.PromptTemplate]:
        """
        Extract system messages and prompts from AutoGen agent.

        Args:
            autogen_agent: AutoGen agent object

        Returns:
            List of Agent Lightning PromptTemplates
        """
        prompts = []

        # Extract system message
        if hasattr(autogen_agent, 'system_message'):
            prompts.append(agl.PromptTemplate(
                name=f"autogen_{autogen_agent.name}_system",
                template=autogen_agent.system_message,
                variables={}
            ))

        # Extract any custom prompts
        if hasattr(autogen_agent, '_prompts'):
            for key, prompt_text in autogen_agent._prompts.items():
                prompts.append(agl.PromptTemplate(
                    name=f"autogen_{key}",
                    template=prompt_text,
                    variables={}
                ))

        return prompts

    @staticmethod
    def extract_functions(autogen_agent) -> List[Dict[str, Any]]:
        """
        Extract function definitions from AutoGen agent.

        Args:
            autogen_agent: AutoGen agent object

        Returns:
            List of function definitions
        """
        functions = []

        if hasattr(autogen_agent, 'function_map'):
            for func_name, func in autogen_agent.function_map.items():
                functions.append({
                    'name': func_name,
                    'function': func,
                    'description': func.__doc__ or f"Function: {func_name}"
                })

        return functions

    @staticmethod
    def wrap_autogen_function(func_def: Dict[str, Any]):
        """
        Wrap AutoGen function for Agent Lightning.

        Args:
            func_def: Function definition dict

        Returns:
            Agent Lightning compatible tool
        """
        @agl.tool(name=func_def['name'])
        def wrapped_function(*args, **kwargs):
            return func_def['function'](*args, **kwargs)

        wrapped_function.__doc__ = func_def['description']
        return wrapped_function

    @staticmethod
    def create_conversation_reward(success_criteria: List[str]):
        """
        Create reward based on AutoGen conversation success.

        Args:
            success_criteria: List of success indicators

        Returns:
            Agent Lightning reward function
        """
        @agl.reward
        def conversation_reward(conversation_history: List[Dict], **kwargs) -> float:
            score = 0.0
            total_criteria = len(success_criteria)

            for criterion in success_criteria:
                # Check if criterion appears in conversation
                for message in conversation_history:
                    if criterion.lower() in message.get('content', '').lower():
                        score += 1.0 / total_criteria
                        break

            return score

        return conversation_reward


# ============================================================================
# CREWAI INTEGRATION
# ============================================================================

class CrewAIIntegration:
    """Integrate CrewAI components into Agent Lightning."""

    @staticmethod
    def extract_crew_components(crew_config: Dict[str, Any]) -> Dict[str, List[Any]]:
        """
        Extract all components from CrewAI configuration.

        Args:
            crew_config: CrewAI crew configuration

        Returns:
            Dict with prompts, tools, and goals
        """
        components = {
            'prompts': [],
            'tools': [],
            'goals': [],
            'backstories': []
        }

        # Extract from agents
        for agent in crew_config.get('agents', []):
            # Extract role as prompt
            if 'role' in agent:
                components['prompts'].append(agl.PromptTemplate(
                    name=f"crewai_role_{agent.get('name', 'agent')}",
                    template=f"Role: {agent['role']}\n\nGoal: {{goal}}\n\nBackstory: {{backstory}}",
                    variables={'goal': agent.get('goal', ''), 'backstory': agent.get('backstory', '')}
                ))

            # Extract goal
            if 'goal' in agent:
                components['goals'].append(agent['goal'])

            # Extract backstory
            if 'backstory' in agent:
                components['backstories'].append(agent['backstory'])

            # Extract tools
            if 'tools' in agent:
                components['tools'].extend(agent['tools'])

        return components

    @staticmethod
    def create_task_completion_reward(task_definition: Dict[str, Any]):
        """
        Create reward based on CrewAI task completion.

        Args:
            task_definition: Task definition dict

        Returns:
            Agent Lightning reward function
        """
        @agl.reward
        def task_reward(output: str, expected_output: str = None, **kwargs) -> float:
            score = 0.0

            # Check if expected output exists
            if expected_output:
                output_lower = output.lower()
                expected_lower = expected_output.lower()

                # Calculate word overlap
                output_words = set(output_lower.split())
                expected_words = set(expected_lower.split())
                overlap = len(output_words & expected_words)
                score = overlap / max(len(expected_words), 1)

            # Check for task-specific criteria
            if 'success_criteria' in task_definition:
                criteria_met = sum(
                    1 for criterion in task_definition['success_criteria']
                    if criterion.lower() in output.lower()
                )
                score = (score + criteria_met / len(task_definition['success_criteria'])) / 2

            return min(1.0, score)

        return task_reward


# ============================================================================
# LANGGRAPH INTEGRATION
# ============================================================================

class LangGraphIntegration:
    """Integrate LangGraph components into Agent Lightning."""

    @staticmethod
    def extract_node_prompts(graph) -> List[agl.PromptTemplate]:
        """
        Extract prompts from LangGraph nodes.

        Args:
            graph: LangGraph graph object

        Returns:
            List of Agent Lightning PromptTemplates
        """
        prompts = []

        if hasattr(graph, 'nodes'):
            for node_name, node_func in graph.nodes.items():
                # Check if node function has prompts
                if hasattr(node_func, 'prompt_template'):
                    prompts.append(agl.PromptTemplate(
                        name=f"langgraph_node_{node_name}",
                        template=node_func.prompt_template,
                        variables={}
                    ))

        return prompts

    @staticmethod
    def extract_edges_as_tools(graph) -> List[Dict[str, Any]]:
        """
        Extract graph edges as conditional routing tools.

        Args:
            graph: LangGraph graph object

        Returns:
            List of routing tool definitions
        """
        tools = []

        if hasattr(graph, 'edges'):
            for edge in graph.edges:
                if hasattr(edge, 'condition'):
                    tools.append({
                        'name': f"route_{edge.source}_to_{edge.target}",
                        'function': edge.condition,
                        'description': f"Routing condition from {edge.source} to {edge.target}"
                    })

        return tools

    @staticmethod
    def create_graph_completion_reward(end_node: str):
        """
        Create reward based on graph execution reaching end node.

        Args:
            end_node: Name of the end node

        Returns:
            Agent Lightning reward function
        """
        @agl.reward
        def graph_reward(execution_trace: List[str], **kwargs) -> float:
            # Reward based on reaching end node
            if end_node in execution_trace:
                # Calculate efficiency (fewer steps = higher reward)
                efficiency = 1.0 / max(len(execution_trace), 1)
                return min(1.0, 0.5 + efficiency * 0.5)
            return 0.0

        return graph_reward


# ============================================================================
# GENERIC FRAMEWORK INTEGRATION
# ============================================================================

class GenericFrameworkIntegration:
    """Generic integration for custom frameworks."""

    @staticmethod
    def scan_for_prompts(module_or_class) -> List[agl.PromptTemplate]:
        """
        Scan module or class for prompt-like attributes.

        Args:
            module_or_class: Python module or class to scan

        Returns:
            List of discovered prompts
        """
        prompts = []

        for attr_name in dir(module_or_class):
            if attr_name.startswith('_'):
                continue

            attr = getattr(module_or_class, attr_name)

            # Check if it's a string that looks like a prompt
            if isinstance(attr, str) and len(attr) > 50 and '{' in attr:
                prompts.append(agl.PromptTemplate(
                    name=f"discovered_{attr_name}",
                    template=attr,
                    variables={}
                ))

        return prompts

    @staticmethod
    def scan_for_functions(module_or_class) -> List[Dict[str, Any]]:
        """
        Scan module or class for tool-like functions.

        Args:
            module_or_class: Python module or class to scan

        Returns:
            List of discovered functions
        """
        functions = []

        for attr_name in dir(module_or_class):
            if attr_name.startswith('_'):
                continue

            attr = getattr(module_or_class, attr_name)

            if callable(attr) and not inspect.isclass(attr):
                functions.append({
                    'name': attr_name,
                    'function': attr,
                    'description': attr.__doc__ or f"Function: {attr_name}",
                    'signature': str(inspect.signature(attr))
                })

        return functions

    @staticmethod
    def create_generic_reward(evaluation_fn: Callable) -> Any:
        """
        Wrap any evaluation function as Agent Lightning reward.

        Args:
            evaluation_fn: Function that returns a score

        Returns:
            Agent Lightning reward function
        """
        @agl.reward
        def generic_reward(*args, **kwargs) -> float:
            result = evaluation_fn(*args, **kwargs)

            # Normalize to 0-1 range
            if isinstance(result, bool):
                return 1.0 if result else 0.0
            elif isinstance(result, (int, float)):
                # Assume 0-100 or 0-1 scale
                if result > 1.0:
                    return result / 100.0
                return max(0.0, min(1.0, result))
            else:
                return 0.5  # Default

        return generic_reward


# ============================================================================
# UNIFIED INTEGRATION MANAGER
# ============================================================================

@dataclass
class IntegratedComponents:
    """Container for integrated framework components."""
    prompts: List[agl.PromptTemplate]
    tools: List[Any]
    rewards: List[Any]
    metadata: Dict[str, Any]


class UnifiedIntegrationManager:
    """Unified manager for all framework integrations."""

    def __init__(self):
        self.components = IntegratedComponents(
            prompts=[],
            tools=[],
            rewards=[],
            metadata={}
        )

    def integrate_langchain(self, langchain_objects: List[Any]):
        """Integrate LangChain components."""
        for obj in langchain_objects:
            # Extract prompts
            prompts = LangChainIntegration.extract_prompt_template(obj)
            self.components.prompts.extend(prompts)

            # Extract tools
            if hasattr(obj, 'tools'):
                tools = LangChainIntegration.extract_tools(obj)
                for tool_def in tools:
                    wrapped = LangChainIntegration.wrap_langchain_tool(tool_def)
                    self.components.tools.append(wrapped)

        self.components.metadata['langchain_count'] = len(langchain_objects)

    def integrate_autogen(self, autogen_agents: List[Any]):
        """Integrate AutoGen components."""
        for agent in autogen_agents:
            # Extract prompts
            prompts = AutoGenIntegration.extract_agent_prompts(agent)
            self.components.prompts.extend(prompts)

            # Extract functions
            functions = AutoGenIntegration.extract_functions(agent)
            for func_def in functions:
                wrapped = AutoGenIntegration.wrap_autogen_function(func_def)
                self.components.tools.append(wrapped)

        self.components.metadata['autogen_count'] = len(autogen_agents)

    def integrate_crewai(self, crew_configs: List[Dict[str, Any]]):
        """Integrate CrewAI components."""
        for config in crew_configs:
            components = CrewAIIntegration.extract_crew_components(config)
            self.components.prompts.extend(components['prompts'])

            # Create task rewards
            for task in config.get('tasks', []):
                reward = CrewAIIntegration.create_task_completion_reward(task)
                self.components.rewards.append(reward)

        self.components.metadata['crewai_count'] = len(crew_configs)

    def integrate_langgraph(self, graphs: List[Any]):
        """Integrate LangGraph components."""
        for graph in graphs:
            # Extract prompts from nodes
            prompts = LangGraphIntegration.extract_node_prompts(graph)
            self.components.prompts.extend(prompts)

            # Extract routing tools
            tools = LangGraphIntegration.extract_edges_as_tools(graph)
            self.components.tools.extend(tools)

        self.components.metadata['langgraph_count'] = len(graphs)

    def integrate_generic(self, modules: List[Any]):
        """Integrate generic framework components."""
        for module in modules:
            # Scan for prompts
            prompts = GenericFrameworkIntegration.scan_for_prompts(module)
            self.components.prompts.extend(prompts)

            # Scan for functions
            functions = GenericFrameworkIntegration.scan_for_functions(module)
            self.components.tools.extend(functions)

        self.components.metadata['generic_count'] = len(modules)

    def get_all_components(self) -> IntegratedComponents:
        """Get all integrated components."""
        return self.components

    def export_config(self, filepath: str):
        """Export integration configuration to JSON."""
        config = {
            'prompts': [
                {'name': p.name, 'template': p.template}
                for p in self.components.prompts
            ],
            'tools': [
                {'name': getattr(t, 'name', str(t))}
                for t in self.components.tools
            ],
            'rewards': [
                {'name': getattr(r, '__name__', str(r))}
                for r in self.components.rewards
            ],
            'metadata': self.components.metadata
        }

        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Initialize integration manager
    manager = UnifiedIntegrationManager()

    # Example: Integrate components from different frameworks
    print("Integrating components from multiple frameworks...")

    # LangChain integration (example)
    # langchain_chain = ...  # Your LangChain chain
    # manager.integrate_langchain([langchain_chain])

    # AutoGen integration (example)
    # autogen_agent = ...  # Your AutoGen agent
    # manager.integrate_autogen([autogen_agent])

    # CrewAI integration (example)
    # crew_config = {...}  # Your CrewAI config
    # manager.integrate_crewai([crew_config])

    # Get all components
    components = manager.get_all_components()
    print(f"Total prompts: {len(components.prompts)}")
    print(f"Total tools: {len(components.tools)}")
    print(f"Total rewards: {len(components.rewards)}")

    # Export configuration
    # manager.export_config("integrated_components.json")
    print("\nIntegration complete!")
