from typing import List
from .models import ProjectSchema

# Sample API registration for Bolt-like registration
def get_api_metadata():
    """
    Mock registration for testing the MCP server metadata scanning.
    """
    return {
        "project_name": "BusyBox",
        "endpoints": [
            "/api/v1/projects/",
            "/api/v1/projects/{id}/",
        ],
        "schemas": ["ProjectSchema"]
    }
