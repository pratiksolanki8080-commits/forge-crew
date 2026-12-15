"""Forge Crew — multi-agent runtime for hard environments."""

from .blackboard import Blackboard
from .mission import Mission, MissionResult, run_mission
from .role import Role

__all__ = ["Blackboard", "Role", "Mission", "MissionResult", "run_mission"]
__version__ = "0.1.0"
