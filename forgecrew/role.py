from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from .blackboard import Blackboard


@dataclass
class RoleBudget:
    limit_usd: float
    spent_usd: float = 0.0

    def can_afford(self, cost: float) -> bool:
        return self.spent_usd + max(0.0, cost) <= self.limit_usd + 1e-12

    def charge(self, cost: float) -> None:
        self.spent_usd += max(0.0, cost)


@dataclass
class Role:
    """
    One agent in the crew.

    step_fn(board, role_ctx) should do one unit of work and return None.
    It can read/write the blackboard and call role_ctx.charge(cost).
    """

    name: str
    step_fn: Callable[[Blackboard, "RoleContext"], None]
    tools: list[str] = field(default_factory=list)
    budget_usd: float = 1.0
    max_steps: int = 10
    _budget: RoleBudget = field(init=False)
    _steps: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        self._budget = RoleBudget(limit_usd=self.budget_usd)

    def context(self) -> "RoleContext":
        return RoleContext(self)


@dataclass
class RoleContext:
    role: Role

    @property
    def name(self) -> str:
        return self.role.name

    @property
    def tools(self) -> list[str]:
        return list(self.role.tools)

    def allow(self, tool: str) -> bool:
        if not self.role.tools:
            return True
        return tool in self.role.tools

    def charge(self, cost_usd: float) -> None:
        if not self.role._budget.can_afford(cost_usd):
            raise RoleKilled(
                f"role '{self.role.name}' budget exceeded",
                kind="budget",
                role=self.role.name,
            )
        self.role._budget.charge(cost_usd)

    def use_tool(self, tool: str, cost_usd: float = 0.0) -> None:
        if not self.allow(tool):
            raise RoleKilled(
                f"role '{self.role.name}' cannot use tool '{tool}'",
                kind="permission",
                role=self.role.name,
            )
        self.charge(cost_usd)


class RoleKilled(Exception):
    def __init__(self, reason: str, *, kind: str, role: str):
        self.reason = reason
        self.kind = kind
        self.role = role
        super().__init__(reason)
