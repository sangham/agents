import hmac
import hashlib
import json
from typing import Dict, Any, Optional
import requests
from github import Github
import os
import logging

logger = logging.getLogger(__name__)

class GitHubWebhookHandler:
    def __init__(self):
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.webhook_secret = os.getenv("GITHUB_WEBHOOK_SECRET")
        self.github_client = Github(self.github_token) if self.github_token else None

    def is_configured(self) -> bool:
        return bool(self.github_token and self.webhook_secret)

    def verify_webhook_signature(self, signature: str, payload: bytes) -> bool:
        if not self.webhook_secret:
            return False
        
        expected_signature = hmac.new(
            self.webhook_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={expected_signature}", signature)

    def create_merge_request(self, repo_name: str, title: str, head: str, base: str, body: str = "") -> Optional[Dict]:
        try:
            if not self.github_client:
                raise Exception("GitHub client not configured")
            
            repo = self.github_client.get_repo(repo_name)
            pr = repo.create_pull(title=title, body=body, head=head, base=base)
            
            return {
                "id": pr.id,
                "number": pr.number,
                "url": pr.html_url,
                "title": pr.title,
                "state": pr.state
            }
        except Exception as e:
            logger.error(f"Error creating merge request: {e}")
            return None

    def merge_pull_request(self, repo_name: str, pr_number: int) -> bool:
        try:
            if not self.github_client:
                raise Exception("GitHub client not configured")
            
            repo = self.github_client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            if pr.mergeable:
                result = pr.merge()
                return result.merged
            return False
        except Exception as e:
            logger.error(f"Error merging PR: {e}")
            return False

    def get_repo_info(self, repo_name: str) -> Optional[Dict]:
        try:
            if not self.github_client:
                raise Exception("GitHub client not configured")
            
            repo = self.github_client.get_repo(repo_name)
            return {
                "name": repo.name,
                "full_name": repo.full_name,
                "url": repo.html_url,
                "default_branch": repo.default_branch
            }
        except Exception as e:
            logger.error(f"Error getting repo info: {e}")
            return None