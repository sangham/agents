import pytest
from app.models import (
    DockerDeployRequest, BuildRequest, GitHubWebhookPayload,
    MergeRequestStatus, BuildStatus
)

def test_docker_deploy_request():
    request = DockerDeployRequest(
        image_name="test/image",
        tag="latest",
        port_mapping={"8000": "8000"},
        environment_vars={"ENV": "test"},
        container_name="test-container"
    )
    
    assert request.image_name == "test/image"
    assert request.tag == "latest"
    assert request.port_mapping == {"8000": "8000"}
    assert request.environment_vars == {"ENV": "test"}
    assert request.container_name == "test-container"

def test_build_request():
    request = BuildRequest(
        job_name="test-job",
        parameters={"BRANCH": "main", "REPO": "test/repo"}
    )
    
    assert request.job_name == "test-job"
    assert request.parameters == {"BRANCH": "main", "REPO": "test/repo"}

def test_github_webhook_payload():
    payload = GitHubWebhookPayload(
        action="closed",
        repository={"full_name": "test/repo", "name": "repo"},
        sender={"login": "testuser"},
        pull_request={"merged": True, "base": {"ref": "main"}}
    )
    
    assert payload.action == "closed"
    assert payload.repository["full_name"] == "test/repo"
    assert payload.pull_request["merged"] is True

def test_enums():
    assert MergeRequestStatus.OPEN.value == "open"
    assert BuildStatus.SUCCESS.value == "SUCCESS"