# Claude-on-Django Project Status

## Project Status
Claude-on-Django v0.2.0 - production-ready. Full rewrite with all functions ported from claude-on-rails.

## Project Overview
Claude-on-Django is an autonomous development framework that leverages AI agent teams for Django development. Developers describe what they want to build, and the swarm coordinates implementation across all Django layers automatically. Built on Django-Bolt for Rust-powered API performance.

## Architecture
- **ProjectAnalyzer**: Detects Django project features (DRF, Django-Bolt, Celery, GraphQL, HTMX, database, deployment)
- **SwarmBuilder**: Generates agent topology based on project analysis
- **SwarmOrchestrator**: Manages 8 specialized PydanticAI agents
- **Configuration**: Global settings with env var overrides
- **MCPSupport**: Django MCP Server integration
- **Sandbox Generator**: AI-powered project scaffolding with CRUD, JWT, OAuth, full test coverage

## Key Commands
- **Generate Project (CLI)**: `django-generate` (interactive) or `django-generate --no-input`
- **Generate Project (manage.py)**: `python manage.py claude_generate`
- **Generate Sandbox**: `make sandbox-init`
- **Generate Custom Sandbox**: `make sandbox-init SANDBOX_PROJECT=MyApp SANDBOX_APP=myapp SANDBOX_ITEM=ticket`
- **Run Tests**: `pytest`
- **Init Swarm Config**: `python manage.py claude_swarm_init`
- **Build Package**: `hatch build`
- **Publish Package**: `hatch publish`

## Agent Roles
1. **Architect** - System design, coordination
2. **Modeler** - Django models, migrations, database
3. **API Specialist** - Django-Bolt API, BoltAPI views, JWT/OAuth, msgspec schemas
4. **Views** - Templates, CBVs, BoltAPI views (full-stack + API)
5. **Services** - Business logic, service layer
6. **QA Engineer** - Unit + integration tests
7. **DevOps** - Docker, CI/CD, deployment
8. **Tasks** - Celery, background jobs (when Celery detected)

## Project Generator (`django-generate`)
After `pip install claude-on-django`, the `django-generate` command is available:
```bash
django-generate                                    # interactive mode
django-generate --project-name MyApp --app-name myapp --item-name ticket
django-generate --no-input                         # defaults: Django-bolt / app / task
```

Also available as Django management command: `python manage.py claude_generate`

Configurable options:
- **--project-name**: Display name (default: Django-bolt)
- **--app-name**: Python module name (default: app)
- **--item-name**: Main CRUD entity (default: task)
- **--path**: Output directory (default: ./{project-slug})
- **--no-input**: Skip interactive prompts
- **--no-migrate**: Skip auto-migration

Features:
- User registration and profiles
- JWT authentication (django-bolt built-in)
- OAuth login (Google, Apple)
- Project CRUD with owner isolation
- Item CRUD with filtering (status, priority, assignee)
- Item assignment and completion endpoints
- Full unit tests (models, services)
- Full integration tests (schemas, service flows)
- Pagination support
- 60k+ RPS via Rust-powered endpoints (Actix Web + PyO3)

## Coding Standards
### General
- Use idiomatic Python and follow PEP8 guidelines.
- Maintain strict type annotations using Pydantic v2 and msgspec.

### Performance Law
- **API Framework**: Use Django-Bolt (BoltAPI, ModelViewSet) for Rust-powered endpoints.
- **API Schemas**: Use `msgspec.Struct` for high-performance serialization.
- **Database Access**: Use asynchronous Django ORM methods (`aget()`, `afilter()`, `asave()`).
- **Authentication**: JWT via django-bolt's JWTAuthentication, OAuth2 for external providers.

## AI Guidelines
- Follow TDD: write/update tests before or alongside implementation.
- Never overwrite user-defined configuration files without checking existence.
- Update `CLAUDE.md` after significant milestones.
