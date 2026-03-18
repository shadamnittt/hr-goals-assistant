import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

EVALUATE_URL = "/api/v1/goals/evaluate"


def test_evaluate_vague_goal_low_score():
    response = client.post(EVALUATE_URL, json={
        "goal_text": "Improve system performance",
        "position": "Backend Developer",
        "department": "IT",
        "quarter": "Q2",
        "year": 2026,
    })
    assert response.status_code == 200
    data = response.json()
    assert "smart_score" in data
    assert data["smart_score"] < 0.7, "Vague goal should have low SMART score"
    assert len(data["criteria"]) == 5
    assert "rewritten_goal" in data
    assert len(data["rewritten_goal"]) > 10
    assert "measurable" in data["weak_criteria"] or "time_bound" in data["weak_criteria"]


def test_evaluate_smart_goal_higher_score():
    response = client.post(EVALUATE_URL, json={
        "goal_text": "Increase test coverage to 80% by end of Q2 2026 through automated unit test implementation.",
        "position": "Backend Developer",
        "department": "IT",
        "quarter": "Q2",
        "year": 2026,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["smart_score"] >= 0.5, "SMART-written goal should score higher"
    assert data["smart_label"] in ("good", "excellent", "fair")


def test_evaluate_returns_all_criteria():
    response = client.post(EVALUATE_URL, json={
        "goal_text": "Deploy new monitoring stack",
        "position": "DevOps Engineer",
        "department": "IT",
        "quarter": "Q3",
        "year": 2026,
    })
    assert response.status_code == 200
    data = response.json()
    criterion_names = {c["criterion"] for c in data["criteria"]}
    assert criterion_names == {"specific", "measurable", "achievable", "relevant", "time_bound"}


def test_evaluate_invalid_request_returns_422():
    response = client.post(EVALUATE_URL, json={
        "goal_text": "",  # too short
        "position": "Backend Developer",
        "department": "IT",
    })
    assert response.status_code == 422
