from fastapi import APIRouter, HTTPException
from app.models import BuildRequest
from app.utils.jenkins_utils import JenkinsManager

router = APIRouter()
jenkins_manager = JenkinsManager()

@router.post("/trigger-build")
async def trigger_build(request: BuildRequest):
    if not jenkins_manager.is_connected():
        raise HTTPException(status_code=500, detail="Jenkins not configured")
    
    build_id = jenkins_manager.trigger_build(
        request.job_name,
        parameters=request.parameters
    )
    
    if not build_id:
        raise HTTPException(status_code=400, detail="Failed to trigger build")
    
    return {"build_id": build_id, "status": "build_triggered"}

@router.get("/build-status/{job_name}/{build_number}")
async def get_build_status(job_name: str, build_number: int):
    status = jenkins_manager.get_build_status(job_name, build_number)
    if not status:
        raise HTTPException(status_code=404, detail="Build not found")
    return status