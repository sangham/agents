import pytest
from fastapi import HTTPException
from app.routes.jenkins import router
from app.models import BuildRequest

@pytest.mark.asyncio
async def test_trigger_build_success(client, mock_jenkins_manager):
    request_data = {
        "job_name": "test-job",
        "parameters": {"BRANCH": "main", "REPO": "test/repo"}
    }
    
    response = client.post("/jenkins/trigger-build", json=request_data)
    
    assert response.status_code == 200
    assert response.json()["build_id"] == 123
    assert response.json()["status"] == "build_triggered"

@pytest.mark.asyncio
async def test_trigger_build_jenkins_not_available(mocker, client):
    mock_manager = mocker.patch("app.routes.jenkins.jenkins_manager")
    mock_manager.is_connected.return_value = False
    
    request_data = {
        "job_name": "test-job",
        "parameters": {"BRANCH": "main"}
    }
    
    response = client.post("/jenkins/trigger-build", json=request_data)
    
    assert response.status_code == 500
    assert "Jenkins not configured" in response.json()["detail"]

@pytest.mark.asyncio
async def test_trigger_build_failure(client, mock_jenkins_manager):
    mock_jenkins_manager.return_value.trigger_build.return_value = None
    
    request_data = {
        "job_name": "test-job",
        "parameters": {"BRANCH": "main"}
    }
    
    response = client.post("/jenkins/trigger-build", json=request_data)
    
    assert response.status_code == 400
    assert "Failed to trigger build" in response.json()["detail"]

@pytest.mark.asyncio
async def test_get_build_status(client, mock_jenkins_manager):
    response = client.get("/jenkins/build-status/test-job/123")
    
    assert response.status_code == 200
    assert response.json()["number"] == 123
    assert response.json()["result"] == "SUCCESS"

@pytest.mark.asyncio
async def test_get_build_status_not_found(client, mock_jenkins_manager):
    mock_jenkins_manager.return_value.get_build_status.return_value = None
    
    response = client.get("/jenkins/build-status/test-job/999")
    
    assert response.status_code == 404
    assert "Build not found" in response.json()["detail"]