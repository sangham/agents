from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from enum import Enum

class MergeRequestStatus(str, Enum):
    OPEN = "open"
    MERGED = "merged"
    CLOSED = "closed"

class BuildStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    RUNNING = "RUNNING"
    PENDING = "PENDING"

class GitHubWebhookPayload(BaseModel):
    action: str
    pull_request: Optional[Dict[str, Any]] = None
    repository: Dict[str, Any]
    sender: Dict[str, Any]

class MergeRequest(BaseModel):
    id: int
    title: str
    url: str
    status: MergeRequestStatus
    source_branch: str
    target_branch: str

class BuildRequest(BaseModel):
    job_name: str
    parameters: Optional[Dict[str, str]] = None

class DockerDeployRequest(BaseModel):
    image_name: str
    tag: str
    port_mapping: Dict[str, str]
    environment_vars: Optional[Dict[str, str]] = None
    container_name: Optional[str] = None