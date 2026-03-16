# Claude-on-Django Project Status

## Project Status
The Claude-on-Django framework is now production-ready at version 0.1.0. The package has been successfully tested, configured, and built for distribution.

## Project Overview
Claude-on-Django is an autonomous development framework for the Django-Bolt ecosystem. It is optimized for high-performance APIs, achieving 60k+ RPS by leveraging the Bolt (Rust/Actix-Web) backend with Django's flexible orchestration.

## Key Commands
- **Build Rust Components**: `just build`
- **Start Django-Bolt Server**: `python manage.py runbolt --dev`
- **Run Tests**: `pytest`
- **Build Package**: `python3 -m build` (Requires `build` package)
- **Publish Package**: `twine upload dist/*` (Requires `twine`)

## Coding Standards
### General
- Use idiomatic Python and follow PEP8 guidelines.
- Maintain strict type annotations across the codebase using Pydantic v2 and msgspec.

### Performance Law
- **API Schemas**: Mandatory use of `msgspec.Struct` for type-safe, high-performance serialization/deserialization.
- **Database Access**: Mandatory use of asynchronous Django ORM methods (e.g., `aget()`, `afilter()`, `asave()`).
- **Avoid Anti-patterns**:
  - Never use synchronous ORM calls in the API layer.
  - Avoid standard `json` library for API responses; use `msgspec` instead.

## AI Guidelines
- **File References**: Use `@filepath` syntax when referencing files in the project.
- **Workflow**:
  - Always maintain a `todo` list in the current context.
  - Follow a TDD (Test-Driven Development) loop: write/update tests before or alongside implementation.
- **Configuration Safety**: Never overwrite user-defined configuration files without checking for existence or prompting for confirmation.
- **Context Management**: Ensure `CLAUDE.md` is updated with architectural decisions and project status after significant milestones.
