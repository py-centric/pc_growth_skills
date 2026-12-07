"""Core functionality for pc_growth_skills."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def calculate_growth_rate(initial: float, final: float, periods: int) -> float:
    """
    Calculate compound growth rate per period.

    Args:
        initial: Starting value (must be positive)
        final: Ending value (must be non-negative)
        periods: Number of periods (must be positive)

    Returns:
        Growth rate per period as a decimal (e.g., 0.05 for 5%)

    Raises:
        ValueError: If inputs are invalid
    """
    if initial <= 0:
        raise ValueError("Initial value must be positive")
    if final < 0:
        raise ValueError("Final value cannot be negative")
    if periods <= 0:
        raise ValueError("Periods must be positive")

    if initial == final:
        return 0.0

    return (final / initial) ** (1.0 / periods) - 1.0


def validate_skill_data(data: dict[str, Any]) -> bool:
    """
    Validate skill data dictionary.

    Args:
        data: Dictionary with skill information

    Returns:
        True if valid, False otherwise

    Required keys: name (str), level (int 1-10), category (str)
    """
    required_keys = {"name", "level", "category"}
    if not all(key in data for key in required_keys):
        return False

    if not isinstance(data["name"], str) or not data["name"].strip():
        return False

    if not isinstance(data["level"], int) or not (1 <= data["level"] <= 10):
        return False

    if not isinstance(data["category"], str) or not data["category"].strip():
        return False

    return True


@dataclass
class SkillTracker:
    """Track skill growth over time."""

    skills: dict[str, dict[str, Any]] = field(default_factory=dict)
    history: list[dict[str, Any]] = field(default_factory=list)

    def add_skill(self, name: str, level: int, category: str) -> bool:
        """Add a new skill. Returns True if added, False if exists."""
        if name in self.skills:
            return False

        if not (1 <= level <= 10):
            raise ValueError("Level must be between 1 and 10")

        self.skills[name] = {
            "name": name,
            "level": level,
            "category": category,
            "created_at": len(self.history),
        }
        self.history.append(
            {"action": "add", "skill": name, "level": level, "category": category}
        )
        return True

    def update_skill(self, name: str, level: int) -> bool:
        """Update skill level. Returns True if updated, False if not found."""
        if name not in self.skills:
            return False

        if not (1 <= level <= 10):
            raise ValueError("Level must be between 1 and 10")

        old_level = self.skills[name]["level"]
        self.skills[name]["level"] = level
        self.history.append(
            {"action": "update", "skill": name, "old_level": old_level, "new_level": level}
        )
        return True

    def get_skill(self, name: str) -> dict[str, Any] | None:
        """Get skill by name. Returns None if not found."""
        return self.skills.get(name)

    def get_skills_by_category(self, category: str) -> list[dict[str, Any]]:
        """Get all skills in a category."""
        return [s for s in self.skills.values() if s["category"] == category]

    def calculate_average_level(self) -> float:
        """Calculate average skill level. Returns 0.0 if no skills."""
        if not self.skills:
            return 0.0
        return sum(s["level"] for s in self.skills.values()) / len(self.skills)

    def get_growth_rate(self, name: str, periods: int) -> float | None:
        """
        Calculate growth rate for a skill over periods.

        Returns None if skill not found or insufficient history.
        """
        skill = self.skills.get(name)
        if not skill:
            return None

        # Find initial level from history
        initial_level = None
        for entry in self.history:
            if entry["skill"] == name and entry["action"] == "add":
                initial_level = entry["level"]
                break

        if initial_level is None:
            return None

        current_level = skill["level"]
        return calculate_growth_rate(initial_level, current_level, periods)