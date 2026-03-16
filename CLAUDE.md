# Claude-on-Django Project Status

## Project Status
Claude-on-Django v0.2.0 - production-ready. Full rewrite with all functions ported from claude-on-rails.

## Project Overview
Claude-on-Django is an autonomous development framework that leverages AI agent teams for Django development. Developers describe what they want to build, and the swarm coordinates implementation across all Django layers automatically.

## Architecture
- **ProjectAnalyzer**: Detects Django project features (DRF, Celery, GraphQL, HTMX, database, deployment)
- **SwarmBuilder**: Generates agent topology based on project analysis
- **SwarmOrchestrator**: Manages 8 specialized PydanticAI agents
- **Configuration**: Global settings with env var overrides
- **MCPSupport**: Django MCP Server integration
- **Sandbox Generator**: AI-powered project scaffolding with CRUD, JWT, OAuth, full test coverage

## Key Commands
- **Run Tests**: `pytest`
- **Generate Sandbox**: `make sandbox-init`
- **Init Swarm Config**: `python manage.py claude_swarm_init`
- **Build Package**: `hatch build`
- **Publish Package**: `hatch publish`

## Agent Roles
1. **Architect** - System design, coordination
2. **Modeler** - Django models, migrations, database
3. **API Specialist** - REST API, DRF, JWT/OAuth, serialization
4. **Views** - Templates, CBVs, UI (full-stack only)
5. **Services** - Business logic, service layer
6. **QA Engineer** - Unit + integration tests
7. **DevOps** - Docker, CI/CD, deployment
8. **Tasks** - Celery, background jobs (when Celery detected)

## Sandbox Generated Project
The sandbox generator creates a complete Task Management API with:
- User registration and profiles
- JWT authentication (SimpleJWT)
- OAuth login (Google, Apple)
- Project CRUD with owner isolation
- Task CRUD with filtering (status, priority, assignee)
- Task assignment and completion endpoints
- Full unit tests (models, services)
- Full integration tests (all API endpoints)
- Pagination support

## Coding Standards
### General
- Use idiomatic Python and follow PEP8 guidelines.
- Maintain strict type annotations using Pydantic v2 and msgspec.

### Performance Law
- **API Schemas**: Use `msgspec.Struct` for high-performance serialization.
- **Database Access**: Use asynchronous Django ORM methods (`aget()`, `afilter()`, `asave()`).
- **Authentication**: JWT for stateless APIs, OAuth2 for external providers.

## AI Guidelines
- Follow TDD: write/update tests before or alongside implementation.
- Never overwrite user-defined configuration files without checking existence.
- Update `CLAUDE.md` after significant milestones.
