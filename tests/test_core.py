"""Tests for pc_growth_skills core module."""

import pytest

from pc_growth_skills.core import (
    SkillTracker,
    calculate_growth_rate,
    validate_skill_data,
)


class TestCalculateGrowthRate:
    """Tests for calculate_growth_rate function."""

    def test_positive_growth(self):
        """Test positive growth rate calculation."""
        result = calculate_growth_rate(100.0, 200.0, 1)
        assert result == 1.0  # 100% growth

    def test_negative_growth(self):
        """Test negative growth rate calculation."""
        result = calculate_growth_rate(200.0, 100.0, 1)
        assert result == -0.5  # -50% growth

    def test_zero_growth(self):
        """Test zero growth rate."""
        result = calculate_growth_rate(100.0, 100.0, 5)
        assert result == 0.0

    def test_compound_growth(self):
        """Test compound growth over multiple periods."""
        # 100 to 121 over 2 periods = 10% per period
        result = calculate_growth_rate(100.0, 121.0, 2)
        assert abs(result - 0.1) < 0.0001

    def test_invalid_initial_zero(self):
        """Test ValueError for zero initial value."""
        with pytest.raises(ValueError, match="Initial value must be positive"):
            calculate_growth_rate(0.0, 100.0, 1)

    def test_invalid_initial_negative(self):
        """Test ValueError for negative initial value."""
        with pytest.raises(ValueError, match="Initial value must be positive"):
            calculate_growth_rate(-100.0, 100.0, 1)

    def test_invalid_final_negative(self):
        """Test ValueError for negative final value."""
        with pytest.raises(ValueError, match="Final value cannot be negative"):
            calculate_growth_rate(100.0, -50.0, 1)

    def test_invalid_periods_zero(self):
        """Test ValueError for zero periods."""
        with pytest.raises(ValueError, match="Periods must be positive"):
            calculate_growth_rate(100.0, 200.0, 0)

    def test_invalid_periods_negative(self):
        """Test ValueError for negative periods."""
        with pytest.raises(ValueError, match="Periods must be positive"):
            calculate_growth_rate(100.0, 200.0, -1)


class TestValidateSkillData:
    """Tests for validate_skill_data function."""

    def test_valid_skill_data(self):
        """Test valid skill data."""
        data = {"name": "Python", "level": 5, "category": "Programming"}
        assert validate_skill_data(data) is True

    def test_missing_name(self):
        """Test missing name key."""
        data = {"level": 5, "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_missing_level(self):
        """Test missing level key."""
        data = {"name": "Python", "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_missing_category(self):
        """Test missing category key."""
        data = {"name": "Python", "level": 5}
        assert validate_skill_data(data) is False

    def test_empty_name(self):
        """Test empty name string."""
        data = {"name": "", "level": 5, "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_whitespace_name(self):
        """Test whitespace-only name."""
        data = {"name": "   ", "level": 5, "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_level_too_low(self):
        """Test level below 1."""
        data = {"name": "Python", "level": 0, "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_level_too_high(self):
        """Test level above 10."""
        data = {"name": "Python", "level": 11, "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_level_not_integer(self):
        """Test level as float."""
        data = {"name": "Python", "level": 5.5, "category": "Programming"}
        assert validate_skill_data(data) is False

    def test_empty_category(self):
        """Test empty category string."""
        data = {"name": "Python", "level": 5, "category": ""}
        assert validate_skill_data(data) is False

    def test_category_not_string(self):
        """Test category as non-string."""
        data = {"name": "Python", "level": 5, "category": 123}
        assert validate_skill_data(data) is False


class TestSkillTracker:
    """Tests for SkillTracker class."""

    def test_add_skill_success(self):
        """Test successful skill addition."""
        tracker = SkillTracker()
        result = tracker.add_skill("Python", 5, "Programming")
        assert result is True
        assert "Python" in tracker.skills
        assert tracker.skills["Python"]["level"] == 5
        assert tracker.skills["Python"]["category"] == "Programming"

    def test_add_skill_duplicate(self):
        """Test adding duplicate skill returns False."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        result = tracker.add_skill("Python", 7, "Programming")
        assert result is False
        assert tracker.skills["Python"]["level"] == 5  # unchanged

    def test_add_skill_invalid_level_low(self):
        """Test adding skill with level too low."""
        tracker = SkillTracker()
        with pytest.raises(ValueError, match="Level must be between 1 and 10"):
            tracker.add_skill("Python", 0, "Programming")

    def test_add_skill_invalid_level_high(self):
        """Test adding skill with level too high."""
        tracker = SkillTracker()
        with pytest.raises(ValueError, match="Level must be between 1 and 10"):
            tracker.add_skill("Python", 11, "Programming")

    def test_update_skill_success(self):
        """Test successful skill update."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        result = tracker.update_skill("Python", 7)
        assert result is True
        assert tracker.skills["Python"]["level"] == 7

    def test_update_skill_not_found(self):
        """Test updating non-existent skill."""
        tracker = SkillTracker()
        result = tracker.update_skill("Python", 7)
        assert result is False

    def test_update_skill_invalid_level(self):
        """Test updating with invalid level."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        with pytest.raises(ValueError, match="Level must be between 1 and 10"):
            tracker.update_skill("Python", 15)

    def test_get_skill_exists(self):
        """Test getting existing skill."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        skill = tracker.get_skill("Python")
        assert skill is not None
        assert skill["name"] == "Python"
        assert skill["level"] == 5

    def test_get_skill_not_exists(self):
        """Test getting non-existent skill."""
        tracker = SkillTracker()
        skill = tracker.get_skill("Python")
        assert skill is None

    def test_get_skills_by_category(self):
        """Test getting skills by category."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        tracker.add_skill("JavaScript", 4, "Programming")
        tracker.add_skill("Design", 3, "Creative")

        prog_skills = tracker.get_skills_by_category("Programming")
        assert len(prog_skills) == 2
        names = {s["name"] for s in prog_skills}
        assert names == {"Python", "JavaScript"}

    def test_get_skills_by_category_empty(self):
        """Test getting skills for non-existent category."""
        tracker = SkillTracker()
        skills = tracker.get_skills_by_category("NonExistent")
        assert skills == []

    def test_calculate_average_level_empty(self):
        """Test average level with no skills."""
        tracker = SkillTracker()
        assert tracker.calculate_average_level() == 0.0

    def test_calculate_average_level(self):
        """Test average level calculation."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        tracker.add_skill("JavaScript", 7, "Programming")
        tracker.add_skill("Design", 4, "Creative")
        assert tracker.calculate_average_level() == 16.0 / 3.0

    def test_get_growth_rate_success(self):
        """Test growth rate calculation for skill."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 2, "Programming")
        tracker.update_skill("Python", 8)
        rate = tracker.get_growth_rate("Python", 3)
        assert rate is not None
        # (8/2)^(1/3) - 1 = 4^(1/3) - 1 ≈ 1.587 - 1 = 0.587
        assert abs(rate - 0.5874) < 0.01

    def test_get_growth_rate_not_found(self):
        """Test growth rate for non-existent skill."""
        tracker = SkillTracker()
        rate = tracker.get_growth_rate("Python", 3)
        assert rate is None

    def test_get_growth_rate_no_history(self):
        """Test growth rate when skill has no add history."""
        tracker = SkillTracker()
        # Manually add skill without history (edge case)
        tracker.skills["Python"] = {"name": "Python", "level": 5, "category": "Programming", "created_at": 0}
        rate = tracker.get_growth_rate("Python", 3)
        assert rate is None

    def test_history_tracking(self):
        """Test that history is tracked correctly."""
        tracker = SkillTracker()
        tracker.add_skill("Python", 5, "Programming")
        tracker.update_skill("Python", 7)

        assert len(tracker.history) == 2
        assert tracker.history[0]["action"] == "add"
        assert tracker.history[0]["skill"] == "Python"
        assert tracker.history[1]["action"] == "update"
        assert tracker.history[1]["old_level"] == 5
        assert tracker.history[1]["new_level"] == 7