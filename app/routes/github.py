from fastapi import APIRouter, HTTPException, BackgroundTasks, Header
from app.models import GitHubWebhookPayload, MergeRequest
from app.utils.github_utils import GitHubWebhookHandler
from app.utils.jenkins_utils import JenkinsManager
from app.utils.docker_utils import DockerManager
import json

router = APIRouter()
github_handler = GitHubWebhookHandler()
jenkins_manager = JenkinsManager()
docker_manager = DockerManager()

@router.post("/webhook")
async def github_webhook(
    payload: GitHubWebhookPayload,
    background_tasks: BackgroundTasks,
    x_hub_signature_256: str = Header(None)
):
    # Verify webhook signature
    raw_payload = json.dumps(payload.dict()).encode()
    if not github_handler.verify_webhook_signature(x_hub_signature_256, raw_payload):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Handle merge events
    if payload.action == "closed" and payload.pull_request and payload.pull_request.get("merged"):
        background_tasks.add_task(handle_merged_pr, payload)
    
    return {"status": "webhook received"}

async def handle_merged_pr(payload: GitHubWebhookPayload):
    """Handle merged pull request by triggering Jenkins build"""
    repo_name = payload.repository["full_name"]
    branch = payload.pull_request["base"]["ref"]
    
    # Trigger Jenkins build
    if jenkins_manager.is_connected():
        build_id = jenkins_manager.trigger_build(
            "ci-cd-pipeline-build",
            parameters={"BRANCH": branch, "REPO": repo_name}
        )
        
        if build_id:
            # Wait for build completion
            build_result = jenkins_manager.wait_for_build_completion("ci-cd-pipeline-build", build_id)
            
            if build_result and build_result.get("result") == "SUCCESS":
                # Deploy using Docker
                image_name = f"{repo_name.lower()}:latest"
                docker_manager.run_container(
                    image_name=image_name,
                    container_name="app-container",
                    ports={"8000": "8000"},
                    environment={"ENV": "production"}
                )

@router.post("/merge-request")
async def create_merge_request(repo: str, title: str, head: str, base: str):
    result = github_handler.create_merge_request(repo, title, head, base)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to create merge request")
    return result

@router.get("/test-access/{repo_name}")
async def test_repo_access(repo_name: str):
    """Test if we can access a repository"""
    repo_info = github_handler.get_repo_info(repo_name)
    if not repo_info:
        raise HTTPException(status_code=404, detail="Repository not found or inaccessible")
    return repo_info