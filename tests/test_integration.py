import pytest
import json
from unittest.mock import patch
from app.main import app
from fastapi.testclient import TestClient

@pytest.mark.asyncio
async def test_health_check(client, mock_docker_manager, mock_jenkins_manager, mock_github_handler):
    response = client.get("/health")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["components"]["github"] is True
    assert response.json()["components"]["jenkins"] is True
    assert response.json()["components"]["docker"] is True

@pytest.mark.asyncio
async def test_root_endpoint(client):
    response = client.get("/")
    
    assert response.status_code == 200
    assert response.json()["message"] == "CI/CD Pipeline API is running"

@pytest.mark.asyncio
async def test_full_integration_flow(client, mocker):
    # Mock all external dependencies
    mock_github = mocker.patch("app.utils.github_utils.GitHubWebhookHandler")
    mock_github.return_value.verify_webhook_signature.return_value = True
    mock_github.return_value.is_configured.return_value = True
    
    mock_jenkins = mocker.patch("app.utils.jenkins_utils.JenkinsManager")
    mock_jenkins.return_value.is_connected.return_value = True
    mock_jenkins.return_value.trigger_build.return_value = 123
    mock_jenkins.return_value.wait_for_build_completion.return_value = {
        "number": 123, "result": "SUCCESS", "building": False
    }
    
    mock_docker = mocker.patch("app.utils.docker_utils.DockerManager")
    mock_docker.return_value.is_connected.return_value = True
    mock_docker.return_value.run_container.return_value = True
    
    # Test webhook handling
    webhook_payload = {
        "action": "closed",
        "repository": {"full_name": "test/repo", "name": "repo"},
        "sender": {"login": "testuser"},
        "pull_request": {"merged": True, "base": {"ref": "main"}, "number": 1}
    }
    
    response = client.post(
        "/github/webhook",
        json=webhook_payload,
        headers={"X-Hub-Signature-256": "test_signature"}
    )
    
    assert response.status_code == 200
    
    # Verify Jenkins was called
    mock_jenkins.return_value.trigger_build.assert_called_once()
    mock_jenkins.return_value.wait_for_build_completion.assert_called_once()
    
    # Verify Docker was called
    mock_docker.return_value.run_container.assert_called_once()