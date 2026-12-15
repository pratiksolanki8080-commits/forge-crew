<div align="center">

# Forge Crew

**Multi-agent runtime for hard environments**

Shared blackboard · per-role budgets · step limits · kill switches  
Built for long multi-step missions where agents must coordinate without burning money or looping forever.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)]()

</div>

---

### The problem

Single-agent demos are easy.  
**Hard multi-step work** is not:

- Complex games / simulations (partial info, long horizons)
- Multi-stage security / ops workflows (recon → pivot → act → report)
- Research pipelines (search → extract → verify → synthesize)

Typical failure modes:
- Agents overwrite each other’s state
- No shared memory of what was already tried
- Soft budgets ignored → surprise cost
- Infinite “one more tool call” loops
- No clean stop when the mission is done or doomed

**Forge Crew** is a small runtime for that world: multiple roles, one shared blackboard, hard ceilings.

---

### What you get

| Piece | Job |
|-------|-----|
| **Blackboard** | Shared structured memory (facts, plans, open tasks, artifacts) |
| **Roles** | Named agents with their own tool allow-lists + budgets |
| **Mission** | Global step limit + global budget + success/fail conditions |
| **Kill Switch** | Same hard ceilings as [agent-kill-switch](https://github.com/pratiksolanki8080-commits/agent-kill-switch) — per role and global |
| **Trace** | Append-only log of who did what and why it stopped |

Not a full “AGI OS”. A **coordination + control** layer you can drop around your own agent functions.

---

### 30-second picture

```
                 ┌──────── MISSION (global budget + step cap) ────────┐
                 │                                                    │
   Scout ──┐     │   ┌──────────────────────────────────────────┐     │
   Analyst ├──►  │   │              BLACKBOARD                  │     │
   Actor  ──┘     │   │  facts · tasks · artifacts · decisions   │     │
                 │   └──────────────────────────────────────────┘     │
                 │              ▲ write / read                         │
                 │              │                                      │
                 │         per-role Guard (money / tools / retries)    │
                 └────────────────────────────────────────────────────┘
```

---

### Quick start

```bash
git clone https://github.com/pratiksolanki8080-commits/forge-crew
cd forge-crew
pip install -e .
python -m forgecrew.demo
```

Minimal code:

```python
from forgecrew import Blackboard, Mission, Role, run_mission

board = Blackboard()

scout = Role(
    name="scout",
    tools=["search", "read"],
    budget_usd=1.0,
    step_fn=my_scout_fn,   # fn(board, role) -> None
)

analyst = Role(
    name="analyst",
    tools=["analyze", "write_note"],
    budget_usd=1.5,
    step_fn=my_analyst_fn,
)

mission = Mission(
    name="recon-and-report",
    roles=[scout, analyst],
    board=board,
    max_steps=20,
    global_budget_usd=3.0,
)

result = run_mission(mission)
print(result.status, result.reason)
print(board.snapshot())
```

---

### Hard environment patterns (what this is for)

**Complex games / sims**  
Roles = scout / planner / executor. Blackboard holds map facts, failed tactics, resources. Global step cap stops infinite play.

**Multi-step security / ops workflows**  
Roles = recon / correlator / reporter. Blackboard holds hosts, evidence, open questions. Permission allow-lists keep each role in its lane. (For *authorized* lab / CTF / your own systems only.)

**Research / OSINT-style pipelines**  
Roles = gatherer / verifier / writer. Blackboard holds sources, claims, contradictions.

Same runtime. Different `step_fn`s.

---

### Design rules

1. **Shared state is explicit** — blackboard, not hidden chat history  
2. **Hard ceilings** — money + steps; model cannot negotiate  
3. **Roles are narrow** — tool allow-lists per role  
4. **Trace everything** — who wrote what, who got killed, why mission ended  
5. **Your brain, our skeleton** — you plug in the actual LLM/tool calls

---

### Status

- [x] Blackboard (facts / tasks / artifacts)
- [x] Role + per-role budget & tool allow-list
- [x] Mission loop with global step + budget caps
- [x] Demo mission (scout → analyst → done)
- [ ] Pluggable LLM adapters
- [ ] Parallel role scheduling
- [ ] Persistence (save/load mission)

---

### Related

- [Agent Kill Switch](https://github.com/pratiksolanki8080-commits/agent-kill-switch) — the single-agent hard ceiling this builds on  
- [Durable Agent](https://github.com/pratiksolanki8080-commits/durable-agent) — crash-resilient single runtime in Rust

---

<div align="center">

**Pratik Solanki** · Agent infrastructure · Open to internships

**Many agents. One board. Hard limits.**

</div>
