import pytest
from unittest.mock import patch

@pytest.fixture
def auth_header(client):
    # Ensure user exists
    client.post(
        "/auth/register",
        json={"name": "P User", "email": "p@example.com", "password": "pwd"}
    )
    res = client.post("/auth/login", data={"username": "p@example.com", "password": "pwd"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@patch("backend.routes.project_routes.generate_ideas")
def test_generate_projects(mock_generate, client, auth_header):
    mock_generate.return_value = [
        {
            "title": "Mock Idea 1",
            "description": "Mock desc",
            "tech_stack": ["Python"],
            "scores": {"uniqueness": 9},
            "ai_confidence": 0.9,
            "cost_estimate": "$0",
            "datasets": []
        }
    ]
    
    res = client.post(
        "/projects/generate",
        headers=auth_header,
        json={
            "domain": "AI",
            "skills": ["Python"],
            "duration": "4 weeks",
            "team_size": 2,
            "difficulty": "Beginner",
            "project_type": "Mini Project",
            "num_ideas": 1,
            "model": "gemini"
        }
    )
    
    assert res.status_code == 200
    data = res.json()
    assert data["domain"] == "AI"
    assert len(data["cards"]) == 1
    assert data["cards"][0]["title"] == "Mock Idea 1"


def test_get_history(client, auth_header):
    res = client.get("/projects/history", headers=auth_header)
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["domain"] == "AI"
