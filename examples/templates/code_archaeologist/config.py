"""Runtime configuration for Code Archaeologist Agent."""

from dataclasses import dataclass
from framework.config import RuntimeConfig

default_config: RuntimeConfig = RuntimeConfig()


@dataclass
class AgentMetadata:
    """Metadata for the Code Archaeologist Agent."""

    name: str = "Code Archaeologist Agent"
    version: str = "1.0.0"
    description: str = (
        "Scans repository structures, profiles code patterns, analyzes technical debt, "
        "and auto-generates comprehensive interactive onboarding guides for developers."
    )
    intro_message: str = (
        "Hello! I am your Code Archaeologist assistant. Give me a local repository path "
        "or a public repository URL, and I will scan the code structure, map dependencies, "
        "identify architectural patterns, and generate a beautiful developer onboarding guide."
    )


metadata: AgentMetadata = AgentMetadata()
