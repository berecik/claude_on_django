import os
import re
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field
import msgspec

# Performance-optimized schemas using msgspec
class MCPMetadata(msgspec.Struct):
    project_name: str
    api_registrations: List[str]
    doc_paths: List[str]

class MCPResource(BaseModel):
    uri: str
    name: str
    description: Optional[str] = None

class MCPServerStructure:
    """
    Structure for an MCP server that gives agents real-time access
    to the Django-Bolt technical documentation and the project's api.py registration metadata.
    """
    def __init__(self, metadata: Optional[MCPMetadata] = None):
        self.metadata = metadata
        self.resources: List[MCPResource] = []

    def register_resource(self, resource: MCPResource):
        self.resources.append(resource)

    async def get_resource_content(self, uri: str) -> str:
        # Implementation to fetch content from the provided URI
        # This would interface with Django-Bolt technical documentation
        pass

    async def scan_api_metadata(self) -> List[str]:
        """
        Logic to parse api.py and extract registration metadata.
        Returns a list of registered endpoints/metadata.
        """
        # Conceptual implementation: in a real Django-Bolt project,
        # we would import the router or parse the file to find registrations.
        api_file = os.path.join(os.getcwd(), "app/api.py")
        registrations = []
        if os.path.exists(api_file):
            with open(api_file, "r") as f:
                content = f.read()
                # Simple heuristic to find @router.get, @router.post etc.
                import re
                matches = re.findall(r'@router\.(get|post|put|delete|patch|options|head)\("([^"]+)"', content)
                for method, path in matches:
                    registrations.append(f"{method.upper()} {path}")

        return registrations or (self.metadata.api_registrations if self.metadata else [])
