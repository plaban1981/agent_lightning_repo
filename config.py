"""
Configuration Module for Comprehension Q&A Agent

This module provides configuration management for the Agent Lightning Q&A system,
including environment settings, model configurations, and training parameters.
"""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import json


# ============================================================================
# ENVIRONMENT CONFIGURATION
# ============================================================================

@dataclass
class EnvironmentConfig:
    """Environment and API configuration."""

    # OpenAI Configuration
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_org_id: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_ORG_ID"))

    # Agent Lightning Store Configuration
    store_type: str = "inmemory"  # "inmemory" or "distributed"
    store_host: str = "localhost"
    store_port: int = 4747

    # Logging and Tracing
    enable_tracing: bool = True
    enable_logging: bool = True
    log_level: str = "INFO"

    # Output Directories
    output_dir: str = "./outputs"
    checkpoint_dir: str = "./checkpoints"
    log_dir: str = "./logs"

    def validate(self) -> bool:
        """Validate configuration settings."""
        if not self.openai_api_key:
            raise ValueError("OpenAI API key not set. Set OPENAI_API_KEY environment variable.")
        return True


# ============================================================================
# MODEL CONFIGURATION
# ============================================================================

@dataclass
class ModelConfig:
    """LLM model configuration."""

    # Primary Model
    model_name: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 500
    top_p: float = 1.0

    # APO Algorithm Models
    apo_critique_model: str = "gpt-4"
    apo_rewrite_model: str = "gpt-4"

    # VERL Algorithm Models
    verl_policy_model: str = "gpt-4"
    verl_value_model: str = "gpt-3.5-turbo"

    # Fallback Models
    fallback_models: List[str] = field(default_factory=lambda: ["gpt-3.5-turbo", "gpt-4"])

    def get_model_config(self) -> Dict:
        """Get model configuration as dict."""
        return {
            "model": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p
        }


# ============================================================================
# TRAINING CONFIGURATION
# ============================================================================

@dataclass
class TrainingConfig:
    """Training algorithm configuration."""

    # Algorithm Selection
    algorithm: str = "APO"  # "APO" or "VERL" or "Baseline"

    # General Training Parameters
    max_epochs: int = 10
    batch_size: int = 8
    n_runners: int = 8  # Parallel execution

    # APO-specific Parameters
    apo_max_iterations: int = 5
    apo_critique_rounds: int = 3
    apo_improvement_threshold: float = 0.05

    # VERL-specific Parameters
    verl_learning_rate: float = 1e-5
    verl_gamma: float = 0.99  # Discount factor
    verl_epsilon: float = 0.1  # Exploration rate
    verl_value_loss_coef: float = 0.5
    verl_entropy_coef: float = 0.01

    # Validation
    val_frequency: int = 1  # Validate every N epochs
    val_metric: str = "reward"  # "reward" or "accuracy"

    # Early Stopping
    early_stopping: bool = True
    patience: int = 3
    min_delta: float = 0.01

    # Checkpointing
    save_checkpoints: bool = True
    checkpoint_frequency: int = 1

    def get_algorithm_config(self) -> Dict:
        """Get algorithm-specific configuration."""
        if self.algorithm == "APO":
            return {
                "max_iterations": self.apo_max_iterations,
                "critique_rounds": self.apo_critique_rounds,
                "improvement_threshold": self.apo_improvement_threshold
            }
        elif self.algorithm == "VERL":
            return {
                "learning_rate": self.verl_learning_rate,
                "gamma": self.verl_gamma,
                "epsilon": self.verl_epsilon,
                "value_loss_coef": self.verl_value_loss_coef,
                "entropy_coef": self.verl_entropy_coef
            }
        else:
            return {}


# ============================================================================
# AGENT CONFIGURATION
# ============================================================================

@dataclass
class AgentConfig:
    """Agent-specific configuration."""

    # Prompt Configuration
    default_prompt_type: str = "factual"  # "factual", "analytical", or "inferential"
    prompt_optimization_enabled: bool = True

    # Tool Configuration
    enable_content_search: bool = True
    enable_keyword_extraction: bool = True
    enable_content_chunking: bool = True
    search_top_k: int = 3
    chunk_size: int = 500

    # Context Management
    max_context_length: int = 4000
    context_overlap: int = 100

    # Response Configuration
    include_reasoning: bool = False
    include_confidence: bool = False
    fallback_response: str = "The answer is not available in the provided context."

    # Reward Configuration
    relevance_weight: float = 0.4
    grounding_weight: float = 0.3
    similarity_weight: float = 0.3
    penalize_no_answer: bool = True
    no_answer_penalty: float = 0.5


# ============================================================================
# DATASET CONFIGURATION
# ============================================================================

@dataclass
class DatasetConfig:
    """Dataset configuration."""

    # Paths
    train_data_path: Optional[str] = None
    val_data_path: Optional[str] = None
    test_data_path: Optional[str] = None

    # Data Processing
    shuffle: bool = True
    train_split: float = 0.8
    val_split: float = 0.1
    test_split: float = 0.1

    # Data Augmentation
    enable_augmentation: bool = False
    augmentation_factor: int = 2

    # Filtering
    min_context_length: int = 50
    max_context_length: int = 5000
    filter_duplicates: bool = True


# ============================================================================
# FRAMEWORK INTEGRATION CONFIGURATION
# ============================================================================

@dataclass
class IntegrationConfig:
    """Configuration for framework integrations."""

    # Enabled Frameworks
    enable_langchain: bool = True
    enable_autogen: bool = True
    enable_crewai: bool = True
    enable_langgraph: bool = True

    # LangChain Settings
    langchain_extract_prompts: bool = True
    langchain_extract_tools: bool = True
    langchain_extract_evaluations: bool = True

    # AutoGen Settings
    autogen_extract_system_messages: bool = True
    autogen_extract_functions: bool = True

    # CrewAI Settings
    crewai_extract_roles: bool = True
    crewai_extract_goals: bool = True
    crewai_extract_tools: bool = True

    # LangGraph Settings
    langgraph_extract_node_prompts: bool = True
    langgraph_extract_edges: bool = True

    # Generic Integration
    enable_generic_scan: bool = True


# ============================================================================
# MASTER CONFIGURATION
# ============================================================================

@dataclass
class MasterConfig:
    """Master configuration combining all settings."""

    environment: EnvironmentConfig = field(default_factory=EnvironmentConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    integration: IntegrationConfig = field(default_factory=IntegrationConfig)

    @classmethod
    def from_file(cls, filepath: str) -> 'MasterConfig':
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)

        return cls(
            environment=EnvironmentConfig(**data.get('environment', {})),
            model=ModelConfig(**data.get('model', {})),
            training=TrainingConfig(**data.get('training', {})),
            agent=AgentConfig(**data.get('agent', {})),
            dataset=DatasetConfig(**data.get('dataset', {})),
            integration=IntegrationConfig(**data.get('integration', {}))
        )

    def to_file(self, filepath: str):
        """Save configuration to JSON file."""
        data = {
            'environment': vars(self.environment),
            'model': vars(self.model),
            'training': vars(self.training),
            'agent': vars(self.agent),
            'dataset': vars(self.dataset),
            'integration': vars(self.integration)
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def validate(self) -> bool:
        """Validate all configuration settings."""
        self.environment.validate()

        # Validate training settings
        if self.training.algorithm not in ["APO", "VERL", "Baseline"]:
            raise ValueError(f"Invalid algorithm: {self.training.algorithm}")

        # Validate agent settings
        if self.agent.default_prompt_type not in ["factual", "analytical", "inferential"]:
            raise ValueError(f"Invalid prompt type: {self.agent.default_prompt_type}")

        # Validate dataset splits
        total_split = self.dataset.train_split + self.dataset.val_split + self.dataset.test_split
        if abs(total_split - 1.0) > 0.01:
            raise ValueError(f"Dataset splits must sum to 1.0, got {total_split}")

        return True


# ============================================================================
# CONFIGURATION PRESETS
# ============================================================================

class ConfigPresets:
    """Pre-configured settings for common scenarios."""

    @staticmethod
    def development() -> MasterConfig:
        """Development configuration with debugging enabled."""
        config = MasterConfig()
        config.training.max_epochs = 2
        config.training.n_runners = 2
        config.environment.log_level = "DEBUG"
        config.model.model_name = "gpt-3.5-turbo"  # Faster for testing
        return config

    @staticmethod
    def production() -> MasterConfig:
        """Production configuration optimized for performance."""
        config = MasterConfig()
        config.training.max_epochs = 20
        config.training.n_runners = 16
        config.environment.log_level = "INFO"
        config.model.model_name = "gpt-4"
        config.training.save_checkpoints = True
        return config

    @staticmethod
    def quick_test() -> MasterConfig:
        """Minimal configuration for quick testing."""
        config = MasterConfig()
        config.training.max_epochs = 1
        config.training.n_runners = 1
        config.training.batch_size = 2
        config.model.model_name = "gpt-3.5-turbo"
        config.training.algorithm = "Baseline"
        return config

    @staticmethod
    def apo_optimization() -> MasterConfig:
        """Configuration optimized for APO algorithm."""
        config = MasterConfig()
        config.training.algorithm = "APO"
        config.training.apo_max_iterations = 10
        config.training.n_runners = 8
        config.model.apo_critique_model = "gpt-4"
        config.model.apo_rewrite_model = "gpt-4"
        config.agent.prompt_optimization_enabled = True
        return config

    @staticmethod
    def verl_training() -> MasterConfig:
        """Configuration optimized for VERL algorithm."""
        config = MasterConfig()
        config.training.algorithm = "VERL"
        config.training.verl_learning_rate = 1e-5
        config.training.n_runners = 16
        config.model.verl_policy_model = "gpt-4"
        config.model.verl_value_model = "gpt-3.5-turbo"
        return config


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    print("Agent Lightning Configuration Examples")
    print("=" * 60)

    # Example 1: Use default configuration
    print("\n1. Default Configuration:")
    config = MasterConfig()
    print(f"   Algorithm: {config.training.algorithm}")
    print(f"   Model: {config.model.model_name}")
    print(f"   Runners: {config.training.n_runners}")

    # Example 2: Development preset
    print("\n2. Development Preset:")
    dev_config = ConfigPresets.development()
    print(f"   Epochs: {dev_config.training.max_epochs}")
    print(f"   Log Level: {dev_config.environment.log_level}")

    # Example 3: Save and load configuration
    print("\n3. Save/Load Configuration:")
    config.to_file("agent_config.json")
    print("   ✓ Configuration saved to agent_config.json")

    loaded_config = MasterConfig.from_file("agent_config.json")
    print("   ✓ Configuration loaded from agent_config.json")

    # Example 4: Validate configuration
    print("\n4. Configuration Validation:")
    try:
        config.validate()
        print("   ✓ Configuration is valid")
    except ValueError as e:
        print(f"   ✗ Configuration error: {e}")

    # Example 5: Custom configuration
    print("\n5. Custom Configuration:")
    custom_config = MasterConfig()
    custom_config.training.algorithm = "APO"
    custom_config.training.n_runners = 12
    custom_config.model.model_name = "gpt-4-turbo"
    custom_config.agent.enable_content_search = True
    print(f"   Algorithm: {custom_config.training.algorithm}")
    print(f"   Runners: {custom_config.training.n_runners}")
    print(f"   Model: {custom_config.model.model_name}")

    print("\n" + "=" * 60)
    print("Configuration module ready!")
