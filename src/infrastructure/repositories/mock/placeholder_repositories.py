"""
Local placeholder repositories used by the hackathon MVP.

These implementations are intentionally lightweight and keep all data in memory.
They are sufficient for local testing, Swagger demos, and batch analysis flows.
"""
import logging

from src.application.interfaces import GoalHistoryRepository, KPIRepository

logger = logging.getLogger(__name__)


class MockKPIRepository(KPIRepository):
    """Return predefined KPI examples grouped by department."""

    _SAMPLE_KPIS: dict[str, list[dict]] = {
        "it": [
            {"name": "Uptime SLA", "target": "99.9%", "unit": "percent"},
            {"name": "MTTR", "target": "< 4h for P1", "unit": "hours"},
            {"name": "Test Coverage", "target": ">= 80%", "unit": "percent"},
            {"name": "Deployment Frequency", "target": ">= 2/week", "unit": "deployments"},
        ],
        "hr": [
            {"name": "Time-to-Hire", "target": "30 days", "unit": "days"},
            {"name": "eNPS", "target": ">= 45", "unit": "score"},
            {"name": "Voluntary Attrition", "target": "<= 12%", "unit": "percent"},
        ],
        "finance": [
            {"name": "Budget Variance", "target": "<= 5%", "unit": "percent"},
            {"name": "Month-close Cycle", "target": "<= 5 days", "unit": "days"},
            {"name": "OpEx Reduction", "target": "10%", "unit": "percent"},
        ],
    }

    def get_kpis_for_department(self, department: str) -> list[dict]:
        return self._SAMPLE_KPIS.get(department.lower(), [])


class MockGoalHistoryRepository(GoalHistoryRepository):
    """Store goal-related events in memory during the current app session."""

    def __init__(self) -> None:
        self._events: list[dict] = []

    def record_event(self, goal_id: str, event_type: str, payload: dict) -> None:
        event = {
            "goal_id": goal_id,
            "event_type": event_type,
            "payload": payload,
        }
        self._events.append(event)
        logger.debug("Goal event recorded: %s", event)

    def get_events(self) -> list[dict]:
        return list(self._events)