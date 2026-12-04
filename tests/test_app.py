import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for testing
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(app_module, "DATABASE", str(test_db))

    app_module.init_db()
    app_module.app.config["TESTING"] = True

    with app_module.app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Student Task Manager" in response.data


def test_add_page(client):
    response = client.get("/add")
    assert response.status_code == 200


def test_add_task(client):
    response = client.post("/add", data={
        "title": "Complete DevOps assignment",
        "description": "Build a CI/CD pipeline",
        "deadline": "2026-12-15"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Complete DevOps assignment" in response.data


def test_complete_task(client):
    client.post("/add", data={
        "title": "Test completion",
        "description": "Testing task completion",
        "deadline": ""
    })

    response = client.post("/complete/1", follow_redirects=True)
    assert response.status_code == 200
    assert b"Completed" in response.data


def test_delete_task(client):
    client.post("/add", data={
        "title": "Task to delete",
        "description": "Testing deletion",
        "deadline": ""
    })

    response = client.post("/delete/1", follow_redirects=True)
    assert response.status_code == 200
    assert b"Task to delete" not in response.data


def test_empty_title_rejected(client):
    response = client.post("/add", data={
        "title": "   ",
        "description": "No title",
        "deadline": ""
    })

    assert response.status_code == 400
    assert b"Task title is required" in response.data
