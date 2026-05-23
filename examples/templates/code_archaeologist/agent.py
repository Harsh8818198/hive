"""Agent graph construction for Code Archaeologist Agent."""

from typing import Any, TYPE_CHECKING
from framework.orchestrator import (
    EdgeSpec,
    EdgeCondition,
    Goal,
    SuccessCriterion,
    Constraint,
    NodeSpec,
)
from framework.orchestrator.edge import GraphSpec
from framework.orchestrator.orchestrator import ExecutionResult, Orchestrator
from framework.host.event_bus import EventBus
from framework.tracker.decision_tracker import DecisionTracker as Runtime
from framework.llm import LiteLLMProvider
from framework.loader.tool_registry import ToolRegistry

from .config import default_config, metadata
from .nodes import (
    intake_node,
    scanner_node,
    profiler_node,
    debt_analyzer_node,
    guide_generator_node,
)

if TYPE_CHECKING:
    from framework.config import RuntimeConfig

# Goal definition
goal: Goal = Goal(
    id="codebase-onboarding-guide",
    name="Codebase Onboarding Guide",
    description=(
        "Scans repository structure, profiles architectural dependency maps, "
        "audits code complexity and technical debt, and generates a structured interactive onboarding guide."
    ),
    success_criteria=[
        SuccessCriterion(
            id="sc-directory-scanned",
            description="All repository folders cataloged with language composition and major config files identified",
            metric="directory_scanned",
            target="true",
            weight=0.25,
        ),
        SuccessCriterion(
            id="sc-architecture-mapped",
            description="Entry points identified and internal module import structure mapped",
            metric="architecture_mapped",
            target="true",
            weight=0.25,
        ),
        SuccessCriterion(
            id="sc-debt-audited",
            description="High complexity code blocks and technical debt audited with concrete refactoring recommendations",
            metric="debt_audited",
            target="true",
            weight=0.25,
        ),
        SuccessCriterion(
            id="sc-guide-delivered",
            description="Interactive onboarding guide generated, saved, and delivered to the developer",
            metric="guide_delivered",
            target="true",
            weight=0.25,
        ),
    ],
    constraints=[
        Constraint(
            id="c-correctness",
            description="Never assume or make up file contents — only document actual codebase patterns identified",
            constraint_type="hard",
            category="quality",
        ),
        Constraint(
            id="c-attribution",
            description="Every code quality issue must identify the specific file and line or block context",
            constraint_type="hard",
            category="quality",
        ),
    ],
)

# Node list
nodes: list[NodeSpec] = [
    intake_node,
    scanner_node,
    profiler_node,
    debt_analyzer_node,
    guide_generator_node,
]

# Edge definitions
edges: list[EdgeSpec] = [
    EdgeSpec(
        id="intake-to-scanner",
        source="intake",
        target="scanner",
        condition=EdgeCondition.ON_SUCCESS,
        priority=1,
    ),
    EdgeSpec(
        id="scanner-to-profiler",
        source="scanner",
        target="profiler",
        condition=EdgeCondition.ON_SUCCESS,
        priority=1,
    ),
    EdgeSpec(
        id="profiler-to-debt-analyzer",
        source="profiler",
        target="debt-analyzer",
        condition=EdgeCondition.ON_SUCCESS,
        priority=1,
    ),
    EdgeSpec(
        id="debt-analyzer-to-guide-generator",
        source="debt-analyzer",
        target="guide-generator",
        condition=EdgeCondition.ON_SUCCESS,
        priority=1,
    ),
]

# Graph configuration
entry_node: str = "intake"
entry_points: dict[str, str] = {"start": "intake"}
pause_nodes: list[str] = []
terminal_nodes: list[str] = ["guide-generator"]


class CodeArchaeologistAgent:
    """
    Code Archaeologist Agent — 5-node full-stack onboarding agent pipeline.
    
    Flow: intake -> scanner -> profiler -> debt-analyzer -> guide-generator
    """

    def __init__(self, config: Any | None = None) -> None:
        """
        Initialize the Code Archaeologist Agent.

        Args:
            config: Optional runtime configuration. Defaults to default_config.
        """
        self.config = config or default_config
        self.goal = goal
        self.nodes = nodes
        self.edges = edges
        self.entry_node = entry_node
        self.entry_points = entry_points
        self.pause_nodes = pause_nodes
        self.terminal_nodes = terminal_nodes
        self._executor: Orchestrator | None = None
        self._graph: GraphSpec | None = None
        self._event_bus: EventBus | None = None
        self._tool_registry: ToolRegistry | None = None

    def _build_graph(self) -> GraphSpec:
        """
        Build the GraphSpec for the Code Archaeologist workflow.

        Returns:
            A GraphSpec defining the agent's logic.
        """
        return GraphSpec(
            id="code-archaeologist-agent-graph",
            goal_id=self.goal.id,
            version="1.0.0",
            entry_node=self.entry_node,
            entry_points=self.entry_points,
            terminal_nodes=self.terminal_nodes,
            pause_nodes=self.pause_nodes,
            nodes=self.nodes,
            edges=self.edges,
            default_model=self.config.model,
            max_tokens=self.config.max_tokens,
            loop_config={
                "max_iterations": 100,
                "max_tool_calls_per_turn": 30,
                "max_history_tokens": 32000,
            },
        )

    def _setup(self) -> Orchestrator:
        """
        Set up the executor with all components (runtime, LLM, tools).

        Returns:
            An initialized Orchestrator instance.
        """
        from pathlib import Path

        storage_path = Path.home() / ".hive" / "agents" / "code_archaeologist"
        storage_path.mkdir(parents=True, exist_ok=True)

        self._event_bus = EventBus()
        self._tool_registry = ToolRegistry()

        mcp_config_path = Path(__file__).parent / "mcp_servers.json"
        if mcp_config_path.exists():
            self._tool_registry.load_mcp_config(mcp_config_path)

        llm = LiteLLMProvider(
            model=self.config.model,
            api_key=self.config.api_key,
            api_base=self.config.api_base,
        )

        tool_executor = self._tool_registry.get_executor()
        tools = list(self._tool_registry.get_tools().values())

        self._graph = self._build_graph()
        runtime = Runtime(storage_path)

        self._executor = Orchestrator(
            runtime=runtime,
            llm=llm,
            tools=tools,
            tool_executor=tool_executor,
            event_bus=self._event_bus,
            storage_path=storage_path,
            loop_config=self._graph.loop_config,
        )

        return self._executor

    async def start(self) -> None:
        """Set up the agent (initialize executor and tools)."""
        if self._executor is None:
            self._setup()

    async def stop(self) -> None:
        """Clean up resources."""
        self._executor = None
        self._event_bus = None

    async def trigger_and_wait(
        self,
        entry_point: str,
        input_data: dict[str, Any],
        timeout: float | None = None,
        session_state: dict[str, Any] | None = None,
    ) -> ExecutionResult | None:
        """Execute the graph and wait for completion."""
        if self._executor is None:
            raise RuntimeError("Agent not started. Call start() first.")
        if self._graph is None:
            raise RuntimeError("Graph not built. Call start() first.")

        return await self._executor.execute(
            graph=self._graph,
            goal=self.goal,
            input_data=input_data,
            session_state=session_state,
        )

    async def run(self, context: dict[str, Any], session_state: dict[str, Any] | None = None) -> ExecutionResult:
        """Run the agent (convenience method for single execution)."""
        await self.start()
        try:
            result = await self.trigger_and_wait("start", context, session_state=session_state)
            return result or ExecutionResult(success=False, error="Execution timeout")
        finally:
            await self.stop()

    def info(self) -> dict[str, Any]:
        """Get agent information for introspection."""
        return {
            "name": metadata.name,
            "version": metadata.version,
            "description": metadata.description,
            "goal": {
                "name": self.goal.name,
                "description": self.goal.description,
            },
            "nodes": [n.id for n in self.nodes],
            "edges": [e.id for e in self.edges],
            "entry_node": self.entry_node,
            "entry_points": self.entry_points,
            "pause_nodes": self.pause_nodes,
            "terminal_nodes": self.terminal_nodes,
            "client_facing_nodes": [n.id for n in self.nodes if n.client_facing],
        }

    def validate(self) -> dict[str, Any]:
        """Validate agent structure for cycles, missing nodes, or invalid edges."""
        errors = []
        warnings = []

        node_ids = {node.id for node in self.nodes}
        for edge in self.edges:
            if edge.source not in node_ids:
                errors.append(f"Edge {edge.id}: source '{edge.source}' not found")
            if edge.target not in node_ids:
                errors.append(f"Edge {edge.id}: target '{edge.target}' not found")

        if self.entry_node not in node_ids:
            errors.append(f"Entry node '{self.entry_node}' not found")

        for terminal in self.terminal_nodes:
            if terminal not in node_ids:
                errors.append(f"Terminal node '{terminal}' not found")

        for ep_id, node_id in self.entry_points.items():
            if node_id not in node_ids:
                errors.append(f"Entry point '{ep_id}' references unknown node '{node_id}'")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
        }


# Create default instance
default_agent: CodeArchaeologistAgent = CodeArchaeologistAgent()
