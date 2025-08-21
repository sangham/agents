#!/bin/bash

# Set test environment variables
export GITHUB_TOKEN="test_token"
export GITHUB_WEBHOOK_SECRET="test_secret"
export JENKINS_URL="http://test-jenkins:8080"
export JENKINS_USER="test_user"
export JENKINS_TOKEN="test_token"

# Run tests
python -m pytest tests/ -v --cov=app --cov-report=html

# Check if tests passed
if [ $? -eq 0 ]; then
    echo "All tests passed!"
else
    echo "Some tests failed!"
    exit 1