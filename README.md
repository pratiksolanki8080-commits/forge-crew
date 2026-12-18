<div align="center">

# Forge Crew

**A lightweight Python prototype for role-based agent coordination.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

*Multiple roles. Shared state. Explicit execution limits.*

</div>

## Overview

Forge Crew is a small coordination skeleton for multi-step workflows. It provides named roles, a shared blackboard for facts and tasks, per-role budgets, tool allow-lists, and a mission-level step and spend cap.

The runtime calls user-supplied Python functions for each role. It does not create or call LLM agents by itself.

## Architecture

```text
                 Mission controller
          global spend cap + step limit
                         |
            +------------+------------+
            |            |            |
          Scout        Analyst      Executor
            |            |            |
            +------------+------------+
                         |
                    Blackboard
             facts · tasks · artifacts · log
```

## Implemented components

- **Blackboard:** thread-protected writes for facts, tasks, artifacts, and an append-only event log.
- **Roles:** user-provided step functions, optional tool allow-lists, per-role spend limits, and per-role step caps.
- **Mission loop:** round-robin role scheduling with mission-wide step and spend limits.
- **Failure reporting:** records role failures and returns a structured mission result.
- **Demo:** a small example mission showing role coordination.

## Quick start

```bash
git clone https://github.com/pratiksolanki8080-commits/forge-crew
cd forge-crew
python -m venv .venv

# Windows
.venv\\Scripts\\activate

# macOS / Linux
source .venv/bin/activate

pip install -e .
python -m forgecrew.demo
```

## Minimal example

```python
from forgecrew import Blackboard, Mission, Role, run_mission

board = Blackboard()

def scout(board, ctx):
    ctx.use_tool("search", cost_usd=0.05)
    board.set_fact("target", "example")

def analyst(board, ctx):
    target = board.get_fact("target")
    board.put_artifact("analysis", {"target": target})

mission = Mission(
    name="research",
    roles=[
        Role(name="scout", step_fn=scout, tools=["search"], budget_usd=1.0),
        Role(name="analyst", step_fn=analyst, budget_usd=1.0),
    ],
    board=board,
    max_steps=10,
    global_budget_usd=2.0,
)

result = run_mission(mission)
print(result.status, result.reason)
```

## Scope and limitations

- Role functions are supplied by the application; no LLM/provider integration is included.
- The mission loop is sequential round-robin, not parallel scheduling.
- Blackboard writes are lock-protected, while reads are simple in-memory lookups.
- Current mission budget accounting is based on costs charged through the role context.
- Persistence, restart recovery, distributed coordination, and trace export are not implemented.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Roadmap

- Add automated tests for mission termination and shared-state behavior.
- Add pluggable LLM/tool adapters.
- Add persistence and resumable mission state.
- Add bounded retries and structured trace export.
- Explore parallel role scheduling with clear concurrency semantics.

## Author

**Pratik Solanki** · [GitHub](https://github.com/pratiksolanki8080-commits) · [Email](mailto:pratiksolanki8080@gmail.com)

