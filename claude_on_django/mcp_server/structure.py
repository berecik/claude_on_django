import os
import re
from typing import List, Optional
from pydantic import BaseModel, Field
import msgspec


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
    to Django technical documentation and the project's API metadata.
    """

    def __init__(self, metadata: Optional[MCPMetadata] = None):
        self.metadata = metadata
        self.resources: List[MCPResource] = []

    def register_resource(self, resource: MCPResource):
        self.resources.append(resource)

    async def get_resource_content(self, uri: str) -> str:
        """Fetch content from the provided URI."""
        pass

    async def scan_api_metadata(self) -> List[str]:
        """
        Parse api.py / urls.py to extract registered endpoints.
        Returns a list of registered endpoints/metadata.
        """
        registrations = []

        # Find app directories to scan
        app_dirs = []
        cwd = os.getcwd()
        for entry in os.listdir(cwd):
            candidate = os.path.join(cwd, entry)
            if os.path.isdir(candidate) and not entry.startswith('.') and entry != '__pycache__':
                if os.path.exists(os.path.join(candidate, '__init__.py')):
                    app_dirs.append(entry)

        for app_dir in app_dirs:
            for filename in ['urls.py', 'api.py']:
                api_file = os.path.join(cwd, app_dir, filename)
                if not os.path.exists(api_file):
                    continue
                with open(api_file, 'r') as f:
                    content = f.read()

                # DRF router registrations
                for path in re.findall(r"router\.register\(['\"]([^'\"]+)['\"]", content):
                    registrations.append(f"CRUD /{path}/")

                # Django URL path patterns
                for path in re.findall(r"path\(['\"]([^'\"]+)['\"]", content):
                    registrations.append(f"ENDPOINT /{path}")

                # BoltAPI function-based views: @api.get("/path"), @api.post("/path"), etc.
                for method, path in re.findall(
                    r'@\w+\.(get|post|put|delete|patch|head|options)\(["\']([^"\']+)["\']', content
                ):
                    registrations.append(f"{method.upper()} {path}")

                # BoltAPI viewsets: @api.viewset("/path")
                for path in re.findall(r'@\w+\.viewset\(["\']([^"\']+)["\']', content):
                    registrations.append(f"CRUD {path}")

        return registrations or (self.metadata.api_registrations if self.metadata else [])
