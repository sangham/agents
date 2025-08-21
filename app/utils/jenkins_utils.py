import os
import logging
from typing import Dict, Optional, Any
from .jenkins_client import JenkinsClient

logger = logging.getLogger(__name__)

class JenkinsManager:
    def __init__(self):
        self.client = JenkinsClient()

    def is_connected(self) -> bool:
        return self.client.is_connected()

    def trigger_build(self, job_name: str, parameters: Dict[str, str] = None) -> Optional[int]:
        return self.client.trigger_build(job_name, parameters)

    def get_build_status(self, job_name: str, build_number: int) -> Optional[Dict]:
        return self.client.get_build_status(job_name, build_number)

    def wait_for_build_completion(self, job_name: str, build_number: int, timeout: int = 1800) -> Optional[Dict]:
        return self.client.wait_for_build_completion(job_name, build_number, timeout)

    def get_job_info(self, job_name: str) -> Optional[Dict]:
        return self.client.get_job_info(job_name)

    def get_build_info(self, job_name: str, build_number: int) -> Optional[Dict]:
        return self.client.get_build_info(job_name, build_number)