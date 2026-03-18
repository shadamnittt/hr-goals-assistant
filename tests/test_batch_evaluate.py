import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

BATCH_URL = "/api/v1/goals/batch-evaluate"


def test_batch_evaluate_returns_all_evaluations():
    response = client.post(BATCH_URL, json={
        "employee_id": "123",
        "position": "Backend Developer",
        "department": "IT",
        "quarter": "Q2",
        "year": 2026,
        "goals": [
            "Improve system performance",
            "Increase test coverage to 80% by the end of Q2 2026",
        ],
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["evaluations"]) == 2
    assert "average_smart_score" in data
    assert 0.0 <= data["average_smart_score"] <= 1.0
    assert isinstance(data["weak_criteria_summary"], dict)
    assert isinstance(data["improvement_suggestions"], list)
    assert len(data["improvement_suggestions"]) >= 1


def test_batch_evaluate_single_goal():
    response = client.post(BATCH_URL, json={
        "position": "HR Business Partner",
        "department": "HR",
        "quarter": "Q1",
        "year": 2026,
        "goals": ["Reduce time-to-hire by 30% by end of Q1 2026"],
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["evaluations"]) == 1
    assert data["average_smart_score"] == data["evaluations"][0]["smart_score"]


def test_batch_evaluate_empty_goals_returns_422():
    response = client.post(BATCH_URL, json={
        "position": "Backend Developer",
        "department": "IT",
        "quarter": "Q2",
        "year": 2026,
        "goals": [],
    })
    assert response.status_code == 422
