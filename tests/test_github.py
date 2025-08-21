import pytest
import json
from fastapi import HTTPException
from app.routes.github import router
from app.models import GitHubWebhookPayload

@pytest.mark.asyncio
async def test_github_webhook_valid_signature(client, mock_github_handler):
    payload = {
        "action": "closed",
        "repository": {"full_name": "test/repo", "name": "repo"},
        "sender": {"login": "testuser"},
        "pull_request": {"merged": True, "base": {"ref": "main"}, "number": 1}
    }
    
    # Create a valid signature for testing
    import hmac
    import hashlib
    secret = "test_secret"
    raw_payload = json.dumps(payload).encode()
    signature = hmac.new(secret.encode(), raw_payload, hashlib.sha256).hexdigest()
    
    response = client.post(
        "/github/webhook",
        json=payload,
        headers={"X-Hub-Signature-256": f"sha256={signature}"}
    )
    
    assert response.status_code == 200
    assert response.json()["status"] == "webhook received"

@pytest.mark.asyncio
async def test_github_webhook_invalid_signature(client, mock_github_handler):
    mock_github_handler.return_value.verify_webhook_signature.return_value = False
    
    payload = {
        "action": "closed",
        "repository": {"full_name": "test/repo"},
        "sender": {"login": "testuser"}
    }
    
    response = client.post(
        "/github/webhook",
        json=payload,
        headers={"X-Hub-Signature-256": "invalid_signature"}
    )
    
    assert response.status_code == 401
    assert "Invalid signature" in response.json()["detail"]

@pytest.mark.asyncio
async def test_create_merge_request_success(client, mock_github_handler):
    response = client.post(
        "/github/merge-request",
        params={
            "repo": "test/repo",
            "title": "Test PR",
            "head": "feature-branch",
            "base": "main"
        }
    )
    
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["title"] == "Test PR"

@pytest.mark.asyncio
async def test_create_merge_request_failure(client, mock_github_handler):
    mock_github_handler.return_value.create_merge_request.return_value = None
    
    response = client.post(
        "/github/merge-request",
        params={
            "repo": "test/repo",
            "title": "Test PR",
            "head": "feature-branch",
            "base": "main"
        }
    )
    
    assert response.status_code == 400
    assert "Failed to create merge request" in response.json()["detail"]