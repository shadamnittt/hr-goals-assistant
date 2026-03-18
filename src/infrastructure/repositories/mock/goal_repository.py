"""
In-memory goal repository — mock implementation.
Goals are stored in memory and reset on restart.

TO REPLACE WITH PostgreSQL:
  1. Implement PostgresGoalRepository(GoalRepository).
  2. Use async SQLAlchemy session.
  3. Swap in container.py.
"""
import uuid
from src.application.interfaces import GoalRepository
from src.domain.entities import Goal


class MockGoalRepository(GoalRepository):
    def __init__(self) -> None:
        self._goals: dict[str, Goal] = {}

    def save(self, goal: Goal) -> Goal:
        if not goal.goal_id:
            goal.goal_id = str(uuid.uuid4())
        self._goals[goal.goal_id] = goal
        return goal

    def get_by_employee(self, employee_id: str) -> list[Goal]:
        return [g for g in self._goals.values() if g.employee_id == employee_id]

    def get_by_id(self, goal_id: str) -> Goal | None:
        return self._goals.get(goal_id)
