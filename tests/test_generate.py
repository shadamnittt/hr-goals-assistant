import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

GENERATE_URL = "/api/v1/goals/generate"


def test_generate_returns_goals():
    response = client.post(GENERATE_URL, json={
        "position": "Backend Developer",
        "department": "IT",
        "quarter": "Q2",
        "year": 2026,
        "quarter_priorities": ["cost reduction", "digitalization"],
        "manager_goals": ["Reduce incident resolution time by 20%"],
    })
    assert response.status_code == 200
    data = response.json()
    assert "goals" in data
    assert data["total"] >= 1
    goal = data["goals"][0]
    assert "goal_text" in goal
    assert "smart_score" in goal
    assert "source_document" in goal
    assert "explanation" in goal
    assert 0.0 <= goal["smart_score"] <= 1.0


def test_generate_includes_source_documents():
    response = client.post(GENERATE_URL, json={
        "position": "Backend Developer",
        "department": "IT",
        "quarter": "Q2",
        "year": 2026,
    })
    assert response.status_code == 200
    data = response.json()
    for goal in data["goals"]:
        src = goal["source_document"]
        assert src["document_id"]
        assert src["title"]
        assert src["excerpt"]
        assert 0.0 <= src["relevance_score"] <= 1.0


def test_generate_for_hr_department():
    response = client.post(GENERATE_URL, json={
        "position": "HR Business Partner",
        "department": "HR",
        "quarter": "Q1",
        "year": 2026,
        "quarter_priorities": ["reduce attrition", "improve eNPS"],
    })
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
