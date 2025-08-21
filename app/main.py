from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from github import Github
from .routes import github, jenkins, docker
from .utils.github_utils import GitHubWebhookHandler
from .utils.jenkins_utils import JenkinsManager
from .utils.docker_utils import DockerManager
import logging
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
test_mode = os.getenv("TEST_MODE", "false").lower() == "true"

if test_mode:
    # Use test credentials only if real ones aren't set
    if not os.getenv("GITHUB_TOKEN"):
        os.environ["GITHUB_TOKEN"] = "test-token"
    if not os.getenv("GITHUB_WEBHOOK_SECRET"):
        os.environ["GITHUB_WEBHOOK_SECRET"] = "test-secret"
    if not os.getenv("JENKINS_URL"):
        os.environ["JENKINS_URL"] = "http://test-jenkins:8080"
    if not os.getenv("JENKINS_USER"):
        os.environ["JENKINS_USER"] = "test-user"
    if not os.getenv("JENKINS_TOKEN"):
        os.environ["JENKINS_TOKEN"] = "test-token"
    
    print("TEST_MODE enabled - using test credentials where needed")
else:
    print("Running with actual credentials from .env file")

app = FastAPI(title="CI/CD Pipeline API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(github.router, prefix="/github", tags=["GitHub"])
app.include_router(jenkins.router, prefix="/jenkins", tags=["Jenkins"])
app.include_router(docker.router, prefix="/docker", tags=["Docker"])

# Global instances (initialize AFTER setting TEST_MODE variables)
github_webhook_handler = GitHubWebhookHandler()
jenkins_manager = JenkinsManager()
docker_manager = DockerManager()

@app.get("/")
async def root():
    return {"message": "CI/CD Pipeline API is running"}

@app.get("/health")
async def health_check():
    # Check if we're in TEST_MODE
    test_mode = os.getenv("TEST_MODE", "false").lower() == "true"
    
    return {"status": "healthy", "components": {
        "github": github_webhook_handler.is_configured() or test_mode,
        "jenkins": jenkins_manager.is_connected(),
        "docker": docker_manager.is_connected()
    }}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)