from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from .routes import github, jenkins, docker
from .utils.github_utils import GitHubWebhookHandler
from .utils.jenkins_utils import JenkinsManager
from .utils.docker_utils import DockerManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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

# Global instances
github_webhook_handler = GitHubWebhookHandler()
jenkins_manager = JenkinsManager()
docker_manager = DockerManager()

@app.get("/")
async def root():
    return {"message": "CI/CD Pipeline API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "components": {
        "github": github_webhook_handler.is_configured(),
        "jenkins": jenkins_manager.is_connected(),
        "docker": docker_manager.is_connected()
    }}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)