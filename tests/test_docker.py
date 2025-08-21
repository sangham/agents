import pytest
from unittest.mock import Mock, patch
from fastapi import HTTPException
from app.routes.docker import router
from app.models import DockerDeployRequest

@pytest.mark.asyncio
async def test_deploy_container_success(client, mock_docker_manager):
    request_data = {
        "image_name": "test/image",
        "tag": "latest",
        "port_mapping": {"8000": "8000"},
        "environment_vars": {"ENV": "test"}
    }
    
    response = client.post("/docker/deploy", json=request_data)
    
    assert response.status_code == 200
    assert response.json()["status"] == "deployed"
    assert response.json()["image"] == "test/image:latest"

@pytest.mark.asyncio
async def test_deploy_container_docker_not_available(mocker, client):
    mock_manager = mocker.patch("app.routes.docker.docker_manager")
    mock_manager.is_connected.return_value = False
    
    request_data = {
        "image_name": "test/image",
        "tag": "latest",
        "port_mapping": {"8000": "8000"}
    }
    
    response = client.post("/docker/deploy", json=request_data)
    
    assert response.status_code == 500
    assert "Docker not available" in response.json()["detail"]

@pytest.mark.asyncio
async def test_deploy_container_failure(client, mock_docker_manager):
    mock_docker_manager.return_value.run_container.return_value = False
    
    request_data = {
        "image_name": "test/image",
        "tag": "latest",
        "port_mapping": {"8000": "8000"}
    }
    
    response = client.post("/docker/deploy", json=request_data)
    
    assert response.status_code == 400
    assert "Failed to deploy container" in response.json()["detail"]

@pytest.mark.asyncio
async def test_list_containers(client, mock_docker_manager):
    response = client.get("/docker/containers")
    
    assert response.status_code == 200
    assert "containers" in response.json()
    assert len(response.json()["containers"]) == 1
    assert response.json()["containers"][0]["name"] == "test_container"