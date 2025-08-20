import docker
import os
import logging
from typing import Dict, List, Optional
import subprocess

logger = logging.getLogger(__name__)

class DockerManager:
    def __init__(self):
        try:
            self.client = docker.from_env()
            self.client.ping()
        except Exception as e:
            logger.error(f"Failed to connect to Docker: {e}")
            self.client = None

    def is_connected(self) -> bool:
        return self.client is not None

    def build_image(self, dockerfile_path: str, tag: str, build_args: Dict = None) -> bool:
        try:
            if not self.client:
                raise Exception("Docker client not configured")
            
            image, logs = self.client.images.build(
                path=dockerfile_path,
                tag=tag,
                buildargs=build_args or {},
                rm=True
            )
            return True
        except Exception as e:
            logger.error(f"Error building image: {e}")
            return False

    def stop_container(self, container_name: str) -> bool:
        try:
            if not self.client:
                raise Exception("Docker client not configured")
            
            container = self.client.containers.get(container_name)
            container.stop()
            container.remove()
            return True
        except docker.errors.NotFound:
            logger.warning(f"Container {container_name} not found")
            return True
        except Exception as e:
            logger.error(f"Error stopping container: {e}")
            return False

    def run_container(self, image_name: str, container_name: str, 
                     ports: Dict[str, str], environment: Dict[str, str] = None) -> bool:
        try:
            if not self.client:
                raise Exception("Docker client not configured")
            
            # Stop existing container if running
            self.stop_container(container_name)
            
            # Run new container
            self.client.containers.run(
                image_name,
                name=container_name,
                ports=ports,
                environment=environment or {},
                detach=True,
                restart_policy={"Name": "always"}
            )
            return True
        except Exception as e:
            logger.error(f"Error running container: {e}")
            return False

    def get_running_containers(self) -> List[Dict]:
        try:
            if not self.client:
                raise Exception("Docker client not configured")
            
            containers = []
            for container in self.client.containers.list():
                containers.append({
                    "id": container.id,
                    "name": container.name,
                    "status": container.status,
                    "image": container.image.tags
                })
            return containers
        except Exception as e:
            logger.error(f"Error getting containers: {e}")
            return []