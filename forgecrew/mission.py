from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from .blackboard import Blackboard
from .role import Role, RoleKilled


@dataclass
class MissionResult:
    status: str  # success | failed | budget | steps | role_killed
    reason: str
    steps: int
    spent_usd: float
    board_snapshot: dict[str, Any]


@dataclass
class Mission:
    name: str
    roles: list[Role]
    board: Blackboard
    max_steps: int = 30
    global_budget_usd: float = 10.0
    success_fn: Callable[[Blackboard], bool] | None = None
    _spent: float = field(default=0.0, init=False)
    _steps: int = field(default=0, init=False)
    _trace: list[dict[str, Any]] = field(default_factory=list, init=False)

    def _charge_global(self, cost: float) -> None:
        self._spent += max(0.0, cost)


def run_mission(mission: Mission) -> MissionResult:
    """
    Round-robin roles until success, failure, or a hard ceiling.
    """
    role_index = 0
    n = len(mission.roles)
    if n == 0:
        return MissionResult("failed", "no roles", 0, 0.0, mission.board.snapshot())

    while mission._steps < mission.max_steps:
        if mission._spent >= mission.global_budget_usd:
            return MissionResult(
                "budget",
                f"global budget hit (${mission._spent:.4f} / ${mission.global_budget_usd:.2f})",
                mission._steps,
                mission._spent,
                mission.board.snapshot(),
            )

        if mission.success_fn and mission.success_fn(mission.board):
            return MissionResult(
                "success",
                "success_fn reported done",
                mission._steps,
                mission._spent,
                mission.board.snapshot(),
            )

        role = mission.roles[role_index % n]
        role_index += 1

        if role._steps >= role.max_steps:
            mission.board.note(f"role {role.name} hit personal step cap", by="runtime")
            # try others; if all capped we'll hit global max_steps
            if all(r._steps >= r.max_steps for r in mission.roles):
                return MissionResult(
                    "steps",
                    "all roles hit personal step caps",
                    mission._steps,
                    mission._spent,
                    mission.board.snapshot(),
                )
            continue

        ctx = role.context()
        spent_before = role._budget.spent_usd

        try:
            role.step_fn(mission.board, ctx)
        except RoleKilled as e:
            mission.board.note(f"role killed: {e.reason}", by="runtime")
            mission._trace.append({"event": "role_killed", "role": e.role, "kind": e.kind})
            return MissionResult(
                "role_killed",
                e.reason,
                mission._steps,
                mission._spent,
                mission.board.snapshot(),
            )
        except Exception as e:  # noqa: BLE001 — surface agent errors cleanly
            mission.board.note(f"role error ({role.name}): {e}", by="runtime")
            return MissionResult(
                "failed",
                f"role '{role.name}' raised: {e}",
                mission._steps,
                mission._spent,
                mission.board.snapshot(),
            )

        delta = role._budget.spent_usd - spent_before
        mission._charge_global(delta)
        role._steps += 1
        mission._steps += 1
        mission._trace.append(
            {"event": "step", "role": role.name, "cost": delta, "step": mission._steps}
        )

    return MissionResult(
        "steps",
        f"global max_steps ({mission.max_steps}) reached",
        mission._steps,
        mission._spent,
        mission.board.snapshot(),
    )
