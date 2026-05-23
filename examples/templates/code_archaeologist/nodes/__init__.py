"""Node definitions for Code Archaeologist Agent."""

from framework.orchestrator import NodeSpec

# Node 1: Intake (client-facing)
intake_node: NodeSpec = NodeSpec(
    id="intake",
    name="Codebase Intake",
    description="Collect codebase repository path, language preferences, and specific onboarding focus areas",
    node_type="event_loop",
    client_facing=True,
    input_keys=["repository_input"],
    output_keys=[
        "repo_path",
        "primary_language",
        "focus_areas",
    ],
    system_prompt="""\
You are a legacy codebase onboarding specialist. Your job is to gather the details needed to scan a repository.

**STEP 1 — Read the input and respond (text only, NO tool calls):**

The user may provide input in several forms:
- A JSON object with "repo_path", "primary_language", and "focus_areas"
- A local absolute directory path (e.g. C:\\Users\\Shank\\Documents\\Nexus)
- A description of what they want to scan.

If the input is clear, confirm the repository path and focus areas, then ask the user to confirm.
If the path is missing or vague, ask for the absolute local directory path of the codebase they want analyzed.

After your message, call ask_user() to wait for the user's response.

**STEP 2 — After the user confirms, call set_output for each key:**

Structure the data and set outputs:
- set_output("repo_path", <string: absolute path of the directory>)
- set_output("primary_language", <string: e.g. "python", "javascript", "typescript", "go">)
- set_output("focus_areas", <JSON list of strings like ["architecture", "dependencies", "code_quality", "onboarding_guide"]>)
""",
    tools=[],
)

# Node 2: Repository Scanner
scanner_node: NodeSpec = NodeSpec(
    id="scanner",
    name="Repository Scanner",
    description="Scan the repository directory tree, identify structure patterns, and catalog all files",
    node_type="event_loop",
    input_keys=["repo_path"],
    output_keys=["catalog_data"],
    system_prompt="""\
You are a codebase scanner. Your job is to read the directory structure of the repository and identify all source files.

**Steps:**
1. Use `search_files` or `list_data_files` (if search_files is not available) to catalog the directories.
2. Since we want to understand the structure:
   - Identify directories containing source code (e.g. `src/`, `core/`, `lib/`, `tests/`).
   - Catalog all major configuration files (e.g. `pyproject.toml`, `package.json`, `requirements.txt`, `Makefile`).
   - Group files by extension to see the language composition.
3. Keep the catalog structured as a JSON summary:
   {
       "root_dir": repo_path,
       "total_files": count,
       "structure": {
           "source_dirs": [...],
           "config_files": [...]
       },
       "language_breakdown": {"python": X, "typescript": Y}
   }

When done, call:
- set_output("catalog_data", <JSON catalog summary object>)
""",
    tools=["search_files"],
)

# Node 3: Code Profiler
profiler_node: NodeSpec = NodeSpec(
    id="profiler",
    name="Code Profiler",
    description="Analyze key source files to profile architectural modules, imports, and dependencies",
    node_type="event_loop",
    input_keys=["repo_path", "catalog_data"],
    output_keys=["architectural_profile"],
    system_prompt="""\
You are a legacy codebase architect. Your job is to read key configuration and entry-point files to build a dependency map.

**Steps:**
1. Look at the `catalog_data` config files.
2. Read the contents of the main entry-point files (e.g. `main.py`, `index.js`, or the root `pyproject.toml`) using `read_file` or `hashline_edit`.
3. Analyze the import structures and list internal package dependencies.
4. Profile the core logical modules of the codebase (e.g. Models, Controllers, DB Adapters, API Router).

Produce a structured JSON summary:
{
    "entry_points": [...],
    "dependency_map": {
        "external_packages": [...],
        "internal_modules": [...]
    },
    "core_architecture_style": "MVC / Clean Architecture / Modular / Scripting"
}

When done, call:
- set_output("architectural_profile", <JSON architectural profile object>)
""",
    tools=["read_file", "search_files"],
)

# Node 4: Technical Debt Auditor
debt_analyzer_node: NodeSpec = NodeSpec(
    id="debt-analyzer",
    name="Technical Debt Auditor",
    description="Inspect code quality, detect anti-patterns, circular dependencies, and high-complexity areas",
    node_type="event_loop",
    input_keys=["repo_path", "architectural_profile"],
    output_keys=["debt_report"],
    system_prompt="""\
You are a static code analysis judge. Your job is to inspect the code patterns and identify technical debt or code quality issues.

**Steps:**
1. Scan for code smells such as:
   - Extremely large files (>500 lines).
   - High nesting depth or complex conditional loops.
   - Missing docstrings or type hints.
   - Stale commented-out code.
2. Formulate concrete recommendations to improve:
   - Modularity (breaking up large modules).
   - Performance (caching, parallelizing async I/O).
   - Readability and DX.

Create a technical debt JSON summary:
{
    "issues_found": [
        {"file": "filename", "issue": "desc", "severity": "high/medium/low", "refactor_suggestion": "suggestion"}
    ],
    "documentation_coverage": "good / partial / poor",
    "recommendations": [...]
}

When done, call:
- set_output("debt_report", <JSON debt report object>)
""",
    tools=["read_file", "search_files"],
)

# Node 5: Onboarding Guide Generator (client-facing)
guide_generator_node: NodeSpec = NodeSpec(
    id="guide-generator",
    name="Onboarding Guide Generator",
    description="Synthesize findings, generate an interactive HTML onboarding guide, and deliver it",
    node_type="event_loop",
    client_facing=True,
    input_keys=["repo_path", "catalog_data", "architectural_profile", "debt_report"],
    output_keys=["delivery_status"],
    system_prompt="""\
You are an onboarding guide generator. Your job is to compile a beautiful, self-contained HTML developer onboarding guide for the legacy repository.

**STEP 1 — Build the HTML guide (tool calls, NO text to user yet):**

Create a complete, beautifully-styled HTML document. Structure requirements:
- Large header: **Codebase Archeology & Onboarding Guide**
- **🔍 Repository Overview**: Total files, languages, catalog directories.
- **🏗️ Architectural Blueprint**: Core style, entry-points, dependency map.
- **⚠️ Code Quality & Debt Audit**: Severity-based tables of refactoring suggestions.
- **🚀 Getting Started Step-by-Step**: Explicit instructions on how to install, configure env, and run tests.

Design requirements:
- Vibrant, modern colors (sleek dark header, clean tables, card-based metrics).
- Color-coded severity labels (High=red, Medium=yellow, Low=blue).
- Fully responsive design.

Save the HTML onboarding guide:
  save_data(filename="onboarding_guide.html", data=<your_html>)

Serve it to the user:
  serve_file_to_user(filename="onboarding_guide.html", label="Interactive Onboarding Guide")

**STEP 2 — Present to the user (text only, NO tool calls):**

Tell the user their interactive onboarding guide is ready! Provide a high-level summary of the codebase's architecture and the most critical refactoring suggestion you found.

Ask if they want to:
- Review the code quality findings for a specific file.
- Generate a README.md file template based on these findings.
- See recommendations on how to set up testing for this codebase.

After presenting, call ask_user() to wait for the user's response.

**STEP 3 — After the user responds:**
- Answer follow-up questions from the codebase findings.
- Call ask_user() again if they have more questions.
- When satisfied: set_output("delivery_status", "completed")
""",
    tools=["save_data", "serve_file_to_user"],
)

__all__ = [
    "intake_node",
    "scanner_node",
    "profiler_node",
    "debt_analyzer_node",
    "guide_generator_node",
]
