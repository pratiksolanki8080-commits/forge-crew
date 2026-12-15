"""
Demo mission: Scout gathers facts, Analyst writes a report.
Hard step + budget ceilings keep it from looping forever.

    python -m forgecrew.demo
"""

from __future__ import annotations

from forgecrew import Blackboard, Mission, Role, run_mission
from forgecrew.role import RoleContext


def scout_step(board: Blackboard, ctx: RoleContext) -> None:
    """Pretend recon / observation in a hard environment."""
    ctx.use_tool("search", cost_usd=0.15)
    found = board.get_fact("targets_seen", 0) + 1
    board.set_fact("targets_seen", found, by=ctx.name)
    board.set_fact(f"obs_{found}", f"signal-{found}", by=ctx.name)
    if found == 1:
        board.add_task("analyze", "Correlate observations", by=ctx.name)
    board.note(f"scout observed target #{found}", by=ctx.name)


def analyst_step(board: Blackboard, ctx: RoleContext) -> None:
    """Turn observations into a short report artifact."""
    ctx.use_tool("analyze", cost_usd=0.25)
    n = int(board.get_fact("targets_seen", 0))
    if n < 2:
        board.note("analyst waiting for more scout data", by=ctx.name)
        return
    report = {
        "summary": f"Correlated {n} observations",
        "notes": [board.get_fact(f"obs_{i}") for i in range(1, n + 1)],
    }
    board.put_artifact("report", report, by=ctx.name)
    board.complete_task("analyze", by=ctx.name)
    board.set_fact("mission_complete", True, by=ctx.name)
    board.note("analyst published report", by=ctx.name)


def success(board: Blackboard) -> bool:
    return bool(board.get_fact("mission_complete"))


def main() -> None:
    board = Blackboard()

    scout = Role(
        name="scout",
        tools=["search", "read"],
        budget_usd=1.0,
        max_steps=5,
        step_fn=scout_step,
    )
    analyst = Role(
        name="analyst",
        tools=["analyze", "write_note"],
        budget_usd=1.5,
        max_steps=5,
        step_fn=analyst_step,
    )

    mission = Mission(
        name="recon-and-report",
        roles=[scout, analyst],
        board=board,
        max_steps=12,
        global_budget_usd=3.0,
        success_fn=success,
    )

    print("Forge Crew — multi-agent demo")
    print("=" * 48)
    print("roles: scout (search) + analyst (analyze)")
    print("global budget: $3.00 | max steps: 12")
    print("=" * 48)
    print()

    result = run_mission(mission)

    print(f"status : {result.status}")
    print(f"reason : {result.reason}")
    print(f"steps  : {result.steps}")
    print(f"spent  : ${result.spent_usd:.4f}")
    print()
    print("blackboard snapshot:")
    snap = result.board_snapshot
    print(f"  facts     : {snap['facts']}")
    print(f"  tasks     : {snap['tasks']}")
    print(f"  artifacts : {snap['artifacts_keys']}")
    print()
    if "report" in board.artifacts:
        print("report:", board.artifacts["report"])


if __name__ == "__main__":
    main()
