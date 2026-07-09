import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["model"] == "gpt-4o-mini"
    assert len(data["tools"]) == 4


def test_agent_run():
    """Test agent endpoint returns proper structure."""
    response = client.post("/agent/run", json={
        "message": "What is 2+2?",
    })
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "conversation_id" in data
    assert "intermediate_steps" in data


def test_conversations_empty():
    response = client.get("/conversations")
    assert response.status_code == 200
    assert "conversations" in response.json()


def test_conversation_not_found():
    response = client.get("/conversations/nonexistent")
    assert response.status_code == 200
    assert response.json()["messages"] == []
