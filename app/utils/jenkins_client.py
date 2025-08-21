import requests
import json
import time
import logging
from typing import Dict, Optional, Any
from urllib.parse import urljoin
import os

logger = logging.getLogger(__name__)

class JenkinsClient:
    def __init__(self):
        self.base_url = os.getenv("JENKINS_URL")
        self.username = os.getenv("JENKINS_USER")
        self.api_token = os.getenv("JENKINS_TOKEN")
        self.session = None
        
        if all([self.base_url, self.username, self.api_token]):
            try:
                self.session = requests.Session()
                self.session.auth = (self.username, self.api_token)
                # Test connection
                response = self.session.get(urljoin(self.base_url, "/api/json"))
                if response.status_code == 200:
                    logger.info("Successfully connected to Jenkins")
                else:
                    logger.error(f"Failed to connect to Jenkins: {response.status_code}")
                    self.session = None
            except Exception as e:
                logger.error(f"Failed to connect to Jenkins: {e}")
                self.session = None
        else:
            logger.warning("Jenkins environment variables not set")

    def is_connected(self) -> bool:
        return self.session is not None

    def trigger_build(self, job_name: str, parameters: Dict[str, str] = None) -> Optional[int]:
        try:
            if not self.is_connected():
                raise Exception("Jenkins client not configured")
            
            # Build URL for triggering job
            url = urljoin(self.base_url, f"/job/{job_name}/buildWithParameters")
            
            # Prepare parameters
            params = parameters or {}
            
            # Trigger build
            response = self.session.post(url, data=params)
            
            if response.status_code in [200, 201]:
                # Extract queue ID from Location header
                location = response.headers.get('Location', '')
                if location:
                    # Try to get the build number from queue
                    queue_url = location.replace('queue', 'queue/api/json')
                    queue_response = self.session.get(queue_url)
                    if queue_response.status_code == 200:
                        queue_data = queue_response.json()
                        if 'executable' in queue_data and 'number' in queue_data['executable']:
                            return queue_data['executable']['number']
                
                # Fallback: get the next build number
                job_info = self.get_job_info(job_name)
                if job_info and 'nextBuildNumber' in job_info:
                    return job_info['nextBuildNumber']
            
            return None
        except Exception as e:
            logger.error(f"Error triggering build: {e}")
            return None

    def get_job_info(self, job_name: str) -> Optional[Dict]:
        try:
            if not self.is_connected():
                raise Exception("Jenkins client not configured")
            
            url = urljoin(self.base_url, f"/job/{job_name}/api/json")
            response = self.session.get(url)
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Error getting job info: {e}")
            return None

    def get_build_info(self, job_name: str, build_number: int) -> Optional[Dict]:
        try:
            if not self.is_connected():
                raise Exception("Jenkins client not configured")
            
            url = urljoin(self.base_url, f"/job/{job_name}/{build_number}/api/json")
            response = self.session.get(url)
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Error getting build info: {e}")
            return None

    def get_build_status(self, job_name: str, build_number: int) -> Optional[Dict]:
        build_info = self.get_build_info(job_name, build_number)
        if not build_info:
            return None
        
        return {
            "number": build_info.get("number"),
            "result": build_info.get("result"),
            "building": build_info.get("building", False),
            "url": build_info.get("url"),
            "timestamp": build_info.get("timestamp")
        }

    def wait_for_build_completion(self, job_name: str, build_number: int, timeout: int = 1800) -> Optional[Dict]:
        try:
            start_time = time.time()
            while time.time() - start_time < timeout:
                build_info = self.get_build_status(job_name, build_number)
                
                if not build_info:
                    return None
                
                if not build_info["building"]:
                    return build_info
                
                time.sleep(10)
            
            return None
        except Exception as e:
            logger.error(f"Error waiting for build completion: {e}")
            return None