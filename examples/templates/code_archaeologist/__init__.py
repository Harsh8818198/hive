"""
Code Archaeologist Agent — Legacy codebase exploration and interactive developer onboarding.

Scans local code repositories, maps dependency structures, audits architectural patterns,
and compiles comprehensive interactive developer onboarding documentation.
"""

from .agent import CodeArchaeologistAgent, default_agent, goal, nodes, edges
from .config import RuntimeConfig, AgentMetadata, default_config, metadata

__version__ = "1.0.0"

__all__ = [
    "CodeArchaeologistAgent",
    "default_agent",
    "goal",
    "nodes",
    "edges",
    "RuntimeConfig",
    "AgentMetadata",
    "default_config",
    "metadata",
]
