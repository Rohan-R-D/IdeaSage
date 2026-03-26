import pytest
from backend import models

def test_add_kanban_task(client, db_session):
    # Setup: Create a dummy user and project card
    user = models.User(name="Test", email="test_kanban@example.com", hashed_password="hashed")
    db_session.add(user)
    db_session.commit()
    
    project = models.Project(user_id=user.id, domain="AI")
    db_session.add(project)
    db_session.commit()
    
    card = models.ProjectCard(project_id=project.id, title="Test Idea")
    db_session.add(card)
    db_session.commit()

    # Test Add Task
    payload = {
        "user_email": "test_kanban@example.com",
        "project_id": card.id
    }
    response = client.post("/kanban/add", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["task_name"] == "Test Idea"
    assert data["status"] == "todo"
    
    # Store ID for next tests
    task_id = data["id"]
    
    # Test Get Board
    response_board = client.get("/kanban/test_kanban@example.com")
    assert response_board.status_code == 200
    board = response_board.json()
    assert len(board["todo"]) == 1
    assert board["todo"][0]["id"] == task_id
    assert len(board["progress"]) == 0
    
    # Test Update Status
    update_payload = {"task_id": task_id, "status": "progress"}
    response_update = client.put("/kanban/update-status", json=update_payload)
    assert response_update.status_code == 200
    assert response_update.json()["status"] == "progress"
    
    # Test board again
    response_board2 = client.get("/kanban/test_kanban@example.com")
    assert len(response_board2.json()["todo"]) == 0
    assert len(response_board2.json()["progress"]) == 1
    
    # Test Delete
    response_delete = client.delete(f"/kanban/{task_id}")
    assert response_delete.status_code == 200
    
    # Test board after delete
    response_board3 = client.get("/kanban/test_kanban@example.com")
    assert len(response_board3.json()["progress"]) == 0
