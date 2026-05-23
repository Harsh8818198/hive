# 🔍 Code Archaeologist Agent

The **Code Archaeologist Agent** is a multi-node AI workflow designed to automate legacy codebase exploration, static code profiling, technical debt auditing, and interactive developer onboarding.

By simply providing the directory path of a local codebase, this agent deep-dives into the codebase to catalog its structure, map dependency graphs, identify high-complexity hot spots, and compile a fully styled interactive onboarding guide.

---

## 🏗️ Architectural Topology

```
                  ┌──────────────────────────┐
                  │ 1. Competitor Intake     │ (Client-facing)
                  └────────────┬─────────────┘
                               ▼
                  ┌──────────────────────────┐
                  │ 2. Repository Scanner    │ (FileSystem Scan)
                  └────────────┬─────────────┘
                               ▼
                  ┌──────────────────────────┐
                  │ 3. Codebase Profiler     │ (Dependency Blueprint)
                  └────────────┬─────────────┘
                               ▼
                  ┌──────────────────────────┐
                  │ 4. Technical Debt Audit  │ (Complexity & Refactoring)
                  └────────────┬─────────────┘
                               ▼
                  ┌──────────────────────────┐
                  │ 5. Onboarding Generator  │ (HTML Delivery)
                  └──────────────────────────┘
```

### 1. Codebase Intake Node
Collects absolute local paths, language context (e.g. Python, JS, Go), and onboarding focus priorities (e.g. databases, architecture design, test quality) interactively from the developer.

### 2. Repository Scanner Node
Crawls the directory tree to catalog file types, map module layouts, identify framework configurations (e.g. `pyproject.toml`, `package.json`), and build a structural catalog.

### 3. Codebase Profiler Node
Reads entry-point modules and system imports to generate a package dependency blueprint and classify the codebase's overall architectural pattern (MVC, modular, monolithic, clean).

### 4. Technical Debt Audit Node
Examines nesting depths, file sizing, docstring coverage, and circular relationships to build a prioritized technical debt table with severity ratings and refactoring suggestions.

### 5. Onboarding Generator Node
Synthesizes the scanning history, compiles a beautifully-styled, self-contained HTML onboarding dashboard, serves the interactive guide to the user, and launches an interactive Q&A session.

---

## 🛠️ Usage

Verify that the agent's structural configuration, nodes, and edges compile successfully:

```bash
uv run python -m examples.templates.code_archaeologist validate
```

View the detailed topological metrics of the agent:

```bash
uv run python -m examples.templates.code_archaeologist info
```

Run the agent in interactive CLI mode to begin codebase onboarding:

```bash
uv run python -m examples.templates.code_archaeologist shell
```
