# Claude-on-Django

## Project Status
Claude-on-Django v0.3.1 — production-ready. Built on Django-Bolt for Rust-powered API performance.

## Architecture
- **ProjectAnalyzer**: Detects Django project features (DRF, Django-Bolt, Celery, GraphQL, HTMX, database, deployment)
- **SwarmBuilder**: Generates agent topology based on project analysis
- **SwarmOrchestrator**: Manages 8 specialized PydanticAI agents
- **Configuration**: Global settings with env var overrides
- **MCPSupport**: Django MCP Server integration with BoltAPI + DRF pattern detection
- **Project Generator**: AI-powered scaffolding with CRUD, JWT, OAuth, full test coverage

## Key Commands
- **Generate Project (CLI)**: `django-generate` (interactive) or `django-generate --no-input`
- **Generate Project (manage.py)**: `python manage.py claude_generate`
- **Generate Sandbox**: `make sandbox-init`
- **Generate Custom Sandbox**: `make sandbox-init SANDBOX_PROJECT=MyApp SANDBOX_APP=myapp SANDBOX_ITEM=ticket`
- **Run Package Tests**: `make test` (21 tests)
- **Run Sandbox Tests**: `make sandbox-test` (41 tests)
- **Run Swarm Verification**: `make sandbox-run` (6 checks)
- **Init Swarm Config**: `python manage.py claude_swarm_init`
- **Build Package**: `make build`
- **Publish Package**: `make publish`

## Agent Roles
1. **Architect** — System design, coordination
2. **Modeler** — Django models, migrations, database
3. **API Specialist** — Django-Bolt API, BoltAPI views, JWT/OAuth, msgspec schemas
4. **Views** — Templates, CBVs, BoltAPI views (full-stack + API)
5. **Services** — Business logic, service layer
6. **QA Engineer** — Unit + integration tests
7. **DevOps** — Docker, CI/CD, deployment
8. **Tasks** — Celery, background jobs (when Celery detected)

## Project Generator (`django-generate`)
After `pip install claude-on-django`, the `django-generate` command is available:
```bash
django-generate                                    # interactive mode
django-generate --project-name MyApp --app-name myapp --item-name ticket
django-generate --no-input                         # defaults: Django-bolt / app / task
```

Also available as Django management command: `python manage.py claude_generate`

Options: `--project-name`, `--app-name`, `--item-name`, `--path`, `--no-input`, `--no-migrate`

Generated features:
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

### Django-Bolt API Reference
```python
from django_bolt import BoltAPI, ModelViewSet, action, JSON, Request, PageNumberPagination
from django_bolt import JWTAuthentication, IsAuthenticated, AllowAny
from django_bolt import create_jwt_for_user, Token
from django_bolt import get_current_user
```

- **API Framework**: Use Django-Bolt (`BoltAPI`, `ModelViewSet`) for Rust-powered endpoints.
- **API Schemas**: Use `msgspec.Struct` for high-performance serialization (NOT DRF serializers).
- **Database Access**: Use asynchronous Django ORM methods (`aget()`, `afilter()`, `asave()`, `acreate()`).
- **Authentication**: JWT via `create_jwt_for_user(user, expires_in=3600, extra_claims=None)`.
- **Token Decode**: `Token.decode(token_str, settings.SECRET_KEY)` — returns Token with `.sub`, `.extras`.
- **Permissions**: `JWTAuthentication` for auth, `IsAuthenticated`/`AllowAny` guards.
- **Custom Actions**: `@action(methods=["POST"], detail=True)` for viewset custom endpoints.
- **Request Parsing**: `msgspec.json.decode(request.body, type=SchemaClass)` for body parsing.
- **Current User**: `user = await get_current_user(request)` inside authenticated endpoints.

## AI Guidelines
- Follow TDD: write/update tests before or alongside implementation.
- Never overwrite user-defined configuration files without checking existence.
- Do NOT use djangorestframework, rest_framework, or SimpleJWT — use django-bolt equivalents.
- Update `CLAUDE.md` after significant milestones.

/file:.claude-on-django/context.md
