import os
import pytest
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient
from app.main import app

# Set test environment variables
os.environ["GITHUB_TOKEN"] = "test_token"
os.environ["GITHUB_WEBHOOK_SECRET"] = "test_secret"
os.environ["JENKINS_URL"] = "http://test-jenkins:8080"
os.environ["JENKINS_USER"] = "test_user"
os.environ["JENKINS_TOKEN"] = "test_token"

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def mock_docker_manager(mocker):
    mock = mocker.patch("app.utils.docker_utils.DockerManager")
    mock.return_value.is_connected.return_value = True
    mock.return_value.run_container.return_value = True
    mock.return_value.get_running_containers.return_value = [
        {"id": "test_id", "name": "test_container", "status": "running"}
    ]
    return mock

@pytest.fixture
def mock_jenkins_manager(mocker):
    mock = mocker.patch("app.utils.jenkins_utils.JenkinsManager")
    mock.return_value.is_connected.return_value = True
    mock.return_value.trigger_build.return_value = 123
    mock.return_value.get_build_status.return_value = {
        "number": 123, "result": "SUCCESS", "building": False
    }
    mock.return_value.wait_for_build_completion.return_value = {
        "number": 123, "result": "SUCCESS", "building": False
    }
    return mock

@pytest.fixture
def mock_github_handler(mocker):
    mock = mocker.patch("app.utils.github_utils.GitHubWebhookHandler")
    mock.return_value.is_configured.return_value = True
    mock.return_value.verify_webhook_signature.return_value = True
    mock.return_value.create_merge_request.return_value = {
        "id": 1, "number": 1, "url": "http://test.com", "title": "Test PR"
    }
    return mock