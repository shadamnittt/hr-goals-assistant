"""
In-memory employee repository for local hackathon demo mode.

This repository loads employee records from JSON seed files and does not depend
on any external database.
"""
import json
from pathlib import Path

from src.application.interfaces import EmployeeRepository
from src.domain.entities import Employee


class MockEmployeeRepository(EmployeeRepository):
    """Load employees from a local JSON seed file."""

    def __init__(self, seed_path: Path) -> None:
        self._employees: dict[str, Employee] = {}
        self._load_seed(seed_path)

    def _load_seed(self, path: Path) -> None:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        for record in data.get("employees", []):
            employee = Employee(
                employee_id=record["employee_id"],
                full_name=record["full_name"],
                position=record["position"],
                department=record["department"],
                manager_id=record.get("manager_id"),
            )
            self._employees[employee.employee_id] = employee

    def get_by_id(self, employee_id: str) -> Employee | None:
        return self._employees.get(employee_id)

    def get_all(self) -> list[Employee]:
        return list(self._employees.values())