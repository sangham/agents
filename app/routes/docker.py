from fastapi import APIRouter, HTTPException
from app.models import DockerDeployRequest
from app.utils.docker_utils import DockerManager

router = APIRouter()
docker_manager = DockerManager()

@router.post("/deploy")
async def deploy_container(request: DockerDeployRequest):
    if not docker_manager.is_connected():
        raise HTTPException(status_code=500, detail="Docker not available")
    
    # Parse port mapping correctly (container_port: host_port)
    ports = {}
    for host_port, container_port in request.port_mapping.items():
        ports[f"{container_port}/tcp"] = int(host_port)
    
    success = docker_manager.run_container(
        image_name=f"{request.image_name}:{request.tag}",
        container_name=request.container_name if hasattr(request, 'container_name') else request.image_name,
        ports=ports,
        environment=request.environment_vars
    )
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to deploy container")
    
    return {"status": "deployed", "image": f"{request.image_name}:{request.tag}"}

@router.get("/containers")
async def list_containers():
    containers = docker_manager.get_running_containers()
    return {"containers": containers}