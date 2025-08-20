import jenkins
import os
import time
import logging
from typing import Dict, Optional, Any

logger = logging.getLogger(__name__)

class JenkinsManager:
    def __init__(self):
        self.jenkins_url = os.getenv("JENKINS_URL")
        self.jenkins_user = os.getenv("JENKINS_USER")
        self.jenkins_token = os.getenv("JENKINS_TOKEN")
        self.client = None
        
        if all([self.jenkins_url, self.jenkins_user, self.jenkins_token]):
            try:
                self.client = jenkins.Jenkins(
                    self.jenkins_url,
                    username=self.jenkins_user,
                    password=self.jenkins_token
                )
                self.client.get_whoami()
            except Exception as e:
                logger.error(f"Failed to connect to Jenkins: {e}")
                self.client = None

    def is_connected(self) -> bool:
        return self.client is not None

    def trigger_build(self, job_name: str, parameters: Dict[str, str] = None) -> Optional[int]:
        try:
            if not self.client:
                raise Exception("Jenkins client not configured")
            
            queue_id = self.client.build_job(job_name, parameters=parameters or {})
            return queue_id
        except Exception as e:
            logger.error(f"Error triggering build: {e}")
            return None

    def get_build_status(self, job_name: str, build_number: int) -> Optional[Dict]:
        try:
            if not self.client:
                raise Exception("Jenkins client not configured")
            
            build_info = self.client.get_build_info(job_name, build_number)
            return {
                "number": build_info["number"],
                "result": build_info.get("result"),
                "building": build_info["building"],
                "url": build_info["url"],
                "timestamp": build_info["timestamp"]
            }
        except Exception as e:
            logger.error(f"Error getting build status: {e}")
            return None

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

    def create_job(self, job_name: str, config_xml: str) -> bool:
        try:
            if not self.client:
                raise Exception("Jenkins client not configured")
            
            self.client.create_job(job_name, config_xml)
            return True
        except Exception as e:
            logger.error(f"Error creating job: {e}")
            return False