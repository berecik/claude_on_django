import os
import sys
import asyncio
from django.core.management.base import BaseCommand, CommandError


# Shared constraints injected into every AI prompt
CONSTRAINTS = """
IMPORTANT CONSTRAINTS — follow exactly:
- This is a SINGLE Django app called 'app'. All imports use 'app.models', 'app.serializers', 'app.views', 'app.services.auth_service'.
- INSTALLED_APPS contains 'rest_framework', 'claude_on_django', 'app'. Do NOT use 'rest_framework_simplejwt.token_blacklist'.
- ROOT_URLCONF = 'app.urls'. There is NO 'config' or 'apps' package.
- settings.DJANGO_SETTINGS_MODULE = 'app.settings'.
- Do NOT use django_filters or any package not in: django, djangorestframework, djangorestframework-simplejwt.
- Do NOT use ImageField. Use URLField for avatar_url.
- Use django.contrib.auth.models.User directly, not get_user_model().
- Output ONLY Python code. No markdown, no comments before/after the code, no ```python fences.
- Keep code concise. No docstrings longer than one line. No verbose comments.
"""


class Command(BaseCommand):
    help = 'Generates a complete sandbox project with CRUD, Users, JWT, OAuth, unit and integration tests.'

    def add_arguments(self, parser):
        parser.add_argument('--path', type=str, default='examples/sandbox',
                            help='Path where to generate the sandbox')

    def handle(self, *args, **options):
        path = options['path']

        # Create directory structure
        for d in ['app', 'app/migrations', 'app/services', 'app/tests']:
            os.makedirs(os.path.join(path, d), exist_ok=True)

        self.stdout.write("Generating sandbox at %s using Claude AI agents..." % path)
        asyncio.run(self._generate_with_ai(path))

        self.stdout.write(self.style.SUCCESS("Sandbox generation complete."))

    async def _generate_with_ai(self, path: str):
        from claude_on_django.orchestrator.swarm import SwarmOrchestrator
        orchestrator = SwarmOrchestrator()

        for init in ['app/__init__.py', 'app/migrations/__init__.py',
                      'app/services/__init__.py', 'app/tests/__init__.py']:
            self._write(os.path.join(path, init), "")

        # -- manage.py --
        self.stdout.write("Generating manage.py...")
        manage_py = self._ai(await orchestrator.run_task(
            "Generate manage.py. DJANGO_SETTINGS_MODULE='app.settings'. "
            "Insert parent directory into sys.path. Output ONLY code.", 'architect'))
        self._write(os.path.join(path, 'manage.py'), manage_py)

        # -- settings.py --
        self.stdout.write("Generating settings.py...")
        settings = self._ai(await orchestrator.run_task(
            "Generate Django settings.py. " + CONSTRAINTS +
            "Include: INSTALLED_APPS, MIDDLEWARE, ROOT_URLCONF='app.urls', TEMPLATES, "
            "DATABASES (sqlite3), AUTH_PASSWORD_VALIDATORS, REST_FRAMEWORK with "
            "JWTAuthentication, IsAuthenticated, PageNumberPagination PAGE_SIZE=20. "
            "SIMPLE_JWT with ACCESS_TOKEN_LIFETIME=60min, REFRESH_TOKEN_LIFETIME=7days, "
            "ROTATE_REFRESH_TOKENS=True. STATIC_URL, DEFAULT_AUTO_FIELD. "
            "Keep it under 80 lines.", 'architect'))
        self._write(os.path.join(path, 'app', 'settings.py'), settings)

        # -- models.py --
        self.stdout.write("Generating models.py...")
        models = self._ai(await orchestrator.run_task(
            "Generate Django models.py. " + CONSTRAINTS +
            "Models: "
            "1) UserProfile: OneToOneField(User), bio TextField, avatar_url URLField, "
            "   __str__ returns 'Profile(username)'. "
            "2) Project: name CharField, description TextField, owner ForeignKey(User), "
            "   created_at, updated_at, ordering=['-created_at'], __str__ returns name. "
            "3) Task: title CharField, description TextField, project ForeignKey(Project), "
            "   assignee ForeignKey(User, null=True), priority CharField with choices "
            "   (low/medium/high/critical, default=medium), status CharField with choices "
            "   (todo/in_progress/in_review/done, default=todo), is_completed BooleanField(default=False), "
            "   created_at, updated_at, ordering=['-created_at'], __str__ returns title. "
            "Add @receiver post_save signal to create UserProfile when User is created. "
            "Define Priority and Status as inner TextChoices classes on Task.", 'modeler'))
        self._write(os.path.join(path, 'app', 'models.py'), models)

        # -- serializers.py --
        self.stdout.write("Generating serializers.py...")
        serializers = self._ai(await orchestrator.run_task(
            "Generate DRF serializers.py. " + CONSTRAINTS +
            "Import from app.models: UserProfile, Project, Task. "
            "Serializers: "
            "1) UserSerializer: ModelSerializer for User, fields=[id,username,email,first_name,last_name], read_only id. "
            "2) UserProfileSerializer: ModelSerializer, nested user=UserSerializer(read_only), fields=[id,user,bio,avatar_url]. "
            "3) UserRegistrationSerializer: Serializer with username, email, password(write_only), "
            "   password_confirm(write_only). validate_username checks uniqueness, validate_email checks uniqueness, "
            "   validate checks passwords match. "
            "4) ProjectSerializer: ModelSerializer, owner=UserSerializer(read_only), task_count=SerializerMethodField "
            "   returning obj.tasks.count(). fields=[id,name,description,owner,task_count,created_at,updated_at]. "
            "5) TaskSerializer: ModelSerializer, fields=[id,title,description,project,assignee,priority,"
            "   status,is_completed,created_at,updated_at], read_only=[id,is_completed,created_at,updated_at]. "
            "6) TaskDetailSerializer: ModelSerializer, nested assignee=UserSerializer(read_only), "
            "   project=ProjectSerializer(read_only). Same fields as TaskSerializer. "
            "7) OAuthLoginSerializer: Serializer with provider=ChoiceField(['google','apple']), access_token=CharField.",
            'api_specialist'))
        self._write(os.path.join(path, 'app', 'serializers.py'), serializers)

        # -- auth_service.py --
        self.stdout.write("Generating auth service...")
        auth_service = self._ai(await orchestrator.run_task(
            "Generate app/services/auth_service.py. " + CONSTRAINTS +
            "Import User from django.contrib.auth.models, RefreshToken from rest_framework_simplejwt.tokens. "
            "Class AuthService with @staticmethod methods: "
            "1) register_user(username, email, password) -> User: creates and returns user. "
            "2) authenticate_user(username, password) -> dict|None: gets user, checks password, "
            "   returns {access, refresh, user_id, username} or None. "
            "3) oauth_login(provider, access_token) -> dict: mock OAuth — creates/gets user with "
            "   username='{provider}_user_{access_token[:8]}', returns {access, refresh, user_id, username, created}. "
            "4) refresh_tokens(refresh_token) -> dict|None: returns {access, refresh} or None on error. "
            "Keep it simple, under 60 lines.", 'services'))
        self._write(os.path.join(path, 'app', 'services', 'auth_service.py'), auth_service)

        # -- views.py --
        self.stdout.write("Generating views.py...")
        views = self._ai(await orchestrator.run_task(
            "Generate DRF views.py. " + CONSTRAINTS +
            "Import from app.models: Project, Task. "
            "Import from app.serializers: UserSerializer, UserProfileSerializer, UserRegistrationSerializer, "
            "  ProjectSerializer, TaskSerializer, TaskDetailSerializer, OAuthLoginSerializer. "
            "Import from app.services.auth_service: AuthService. "
            "IMPORTANT — AuthService method signatures: "
            "  register_user(username, email, password) -> User "
            "  authenticate_user(username, password) -> dict with keys {access, refresh, user_id, username} or None "
            "  oauth_login(provider, access_token) -> dict with keys {access, refresh, user_id, username, created} "
            "  refresh_tokens(refresh_token) -> dict with keys {access, refresh} or None "
            "Views: "
            "1) RegisterView(APIView): permission AllowAny, post validates UserRegistrationSerializer, "
            "   calls AuthService.register_user(data['username'], data['email'], data['password']), "
            "   returns UserSerializer(user).data with status 201. "
            "2) LoginView(APIView): permission AllowAny, post gets username and password from request.data, "
            "   calls AuthService.authenticate_user(username, password), if None returns 401, else returns the dict. "
            "3) OAuthLoginView(APIView): permission AllowAny, post validates OAuthLoginSerializer, "
            "   calls AuthService.oauth_login(data['provider'], data['access_token']), returns the dict directly. "
            "4) RefreshTokenView(APIView): permission AllowAny, post gets 'refresh' from request.data, "
            "   calls AuthService.refresh_tokens(refresh), if None returns 401, else returns the dict. "
            "5) UserProfileView(RetrieveUpdateAPIView): serializer=UserProfileSerializer, get_object returns request.user.profile. "
            "6) ProjectViewSet(ModelViewSet): serializer=ProjectSerializer, queryset filtered by owner=request.user, "
            "   perform_create saves owner=request.user. "
            "7) TaskViewSet(ModelViewSet): get_serializer_class returns TaskDetailSerializer for retrieve else TaskSerializer. "
            "   Queryset filtered by project__owner=request.user. Filter by query params: status, priority, assignee. "
            "   @action assign(detail=True, methods=['patch']): gets assignee_id from request.data, returns 400 if missing, "
            "   looks up User by id (404 if not found), sets task.assignee, saves, returns TaskSerializer data. "
            "   @action complete(detail=True, methods=['patch']): sets is_completed=True, status='done', saves, returns TaskSerializer data.",
            'api_specialist'))
        self._write(os.path.join(path, 'app', 'views.py'), views)

        # -- urls.py --
        self.stdout.write("Generating urls.py...")
        urls = self._ai(await orchestrator.run_task(
            "Generate app/urls.py. " + CONSTRAINTS +
            "Import from app import views. Use DefaultRouter, register 'projects' and 'tasks' "
            "with basename='project' and basename='task' (required because ViewSets use get_queryset not queryset). "
            "URL patterns: "
            "  api/ -> include(router.urls) "
            "  api/auth/register/ -> RegisterView, name='register' "
            "  api/auth/login/ -> LoginView, name='login' "
            "  api/auth/oauth/ -> OAuthLoginView, name='oauth-login' "
            "  api/auth/refresh/ -> RefreshTokenView, name='token-refresh' "
            "  api/auth/profile/ -> UserProfileView, name='user-profile' "
            "No admin URL. Output ONLY code.", 'architect'))
        self._write(os.path.join(path, 'app', 'urls.py'), urls)

        # -- unit tests --
        self.stdout.write("Generating unit tests...")
        unit_tests = self._ai(await orchestrator.run_task(
            "Generate app/tests/test_models.py. " + CONSTRAINTS +
            "Import from django.test: TestCase. Import from django.contrib.auth.models: User. "
            "Import from app.models: UserProfile, Project, Task. "
            "Import from app.services.auth_service: AuthService. "
            "IMPORTANT — model fields: "
            "  UserProfile: user, bio (default ''), avatar_url (default ''). __str__ returns 'Profile(username)'. "
            "  Project: owner, name, description, created_at, updated_at. NO is_active field. "
            "  Task: project, assignee, title, description, priority, status, is_completed, created_at, updated_at. "
            "  Task has NO created_by field. Create tasks with Task.objects.create(project=p, title='X'). "
            "IMPORTANT — AuthService return types: "
            "  register_user(username, email, password) returns a User object (NOT a dict). "
            "  authenticate_user(username, password) returns dict {access, refresh, user_id, username} or None (does NOT raise). "
            "  oauth_login(provider, access_token) takes exactly 2 args, returns dict {access, refresh, user_id, username, created}. "
            "  refresh_tokens(refresh_token) returns dict {access, refresh} or None (does NOT raise). "
            "Test classes: "
            "1) UserProfileModelTest: test profile auto-created on User.create_user, "
            "   test str(profile) == 'Profile(username)', test bio and avatar_url defaults. "
            "2) ProjectModelTest: test create (assert name and owner), test __str__, test ordering (newest first). "
            "3) TaskModelTest: test create defaults (priority='medium', status='todo', is_completed=False), test __str__, "
            "   test with assignee, test priority choices (low/medium/high/critical), test status choices (todo/in_progress/in_review/done). "
            "4) AuthServiceTest: "
            "   test_register_user: call register_user, assert returned User has correct username/email. "
            "   test_authenticate_success: create user, call authenticate_user, assertIn 'access' in result. "
            "   test_authenticate_wrong_password: call authenticate_user with wrong pass, assertIsNone(result). "
            "   test_authenticate_not_found: call authenticate_user with unknown user, assertIsNone(result). "
            "   test_oauth_login_creates_user: call oauth_login('google','tok123'), assertIn 'access', assertTrue created. "
            "   test_oauth_login_returns_existing: call oauth_login twice with same args, assertFalse created on second call. "
            "   test_refresh_tokens_valid: create user, authenticate, call refresh_tokens(result['refresh']), assertIn 'access'. "
            "   test_refresh_tokens_invalid: call refresh_tokens('bad'), assertIsNone(result). "
            "Keep under 120 lines.", 'qa_engineer'))
        self._write(os.path.join(path, 'app', 'tests', 'test_models.py'), unit_tests)

        # -- integration tests --
        self.stdout.write("Generating integration tests...")
        integration_tests = self._ai(await orchestrator.run_task(
            "Generate app/tests/test_api.py. " + CONSTRAINTS +
            "Import from django.test: TestCase. Import from rest_framework.test: APIClient. "
            "Import from rest_framework: status. Import from django.urls: reverse. "
            "Import from django.contrib.auth.models: User. Import from app.models: Project, Task. "
            "Use self.client = APIClient() and self.client.force_authenticate(user=self.user) in setUp. "
            "URL names: 'register', 'login', 'oauth-login', 'token-refresh', 'user-profile', "
            "'project-list', 'project-detail', 'task-list', 'task-detail', 'task-assign', 'task-complete'. "
            "IMPORTANT — API response formats: "
            "  POST /register/ with {username, email, password, password_confirm} -> 201, returns UserSerializer data (flat dict with username, email, etc). "
            "  POST /login/ with {username, password} -> 200, returns flat dict {access, refresh, user_id, username}. NOT nested tokens. "
            "  POST /oauth/ with {provider, access_token} -> 200, returns flat dict {access, refresh, user_id, username, created}. "
            "  POST /refresh/ with {refresh} -> 200, returns {access, refresh}. "
            "  GET /profile/ -> 200, returns UserProfileSerializer data: {id, user: {username,...}, bio, avatar_url}. "
            "  PATCH /profile/ with {bio: 'text'} -> 200, updates profile fields. "
            "  Task.objects.create(project=p, title='X') — NO created_by field. "
            "  Registration uses 'password_confirm' (NOT 'password2'). "
            "  assign and complete use PATCH method (NOT POST). "
            "  assign sends {assignee_id: user.id} (NOT user_id). "
            "  complete sets status to 'done' (NOT 'completed'). "
            "  Paginated list endpoints return {count, next, previous, results: [...]}. "
            "Test classes: "
            "1) AuthAPITest: register success (assert 201, assert data has 'username'), "
            "   register password mismatch (password vs password_confirm, assert 400), "
            "   register duplicate (assert 400), "
            "   login success (assert 200, assertIn 'access' and 'refresh' in data), "
            "   login invalid (assert 401), "
            "   oauth login (post with provider='google', assert 200, assertIn 'access'), "
            "   oauth invalid provider (assert 400), "
            "   refresh token valid (login first, use data['refresh'], assert 200), "
            "   refresh token invalid (assert 401). "
            "2) ProfileAPITest: get profile (assert 200, data['user']['username']), "
            "   update profile (patch bio, assert 200), unauthenticated (assert 401). "
            "3) ProjectAPITest: create, list, owner isolation, update, delete, task_count. "
            "4) TaskAPITest: create, list, filter by status/priority/assignee, update, delete, "
            "   assign (PATCH with assignee_id), assign missing (PATCH empty, 400), assign invalid user (PATCH, 404), "
            "   complete (PATCH, assert is_completed=True and status='done'), owner isolation, "
            "   pagination (create 25 tasks, assert len(results)==20 and count==25). "
            "Keep under 200 lines.", 'qa_engineer'))
        self._write(os.path.join(path, 'app', 'tests', 'test_api.py'), integration_tests)

        self._write(os.path.join(path, 'requirements.txt'), REQUIREMENTS_TXT)
        self._write(os.path.join(path, 'README.md'), README_MD)
        self._write(os.path.join(path, 'Makefile'), SANDBOX_MAKEFILE)

    # ------------------------------------------------------------------ #
    #  Helpers
    # ------------------------------------------------------------------ #

    def _write(self, filepath: str, content: str):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            f.write(content)
        self.stdout.write(self.style.SUCCESS("  Created %s" % os.path.basename(filepath)))

    def _ai(self, content: str) -> str:
        """Clean AI response. Raise if the API returned an error."""
        if content.startswith("# Error"):
            raise CommandError(content)
        return self._clean(content)

    def _clean(self, content: str) -> str:
        if "```" in content:
            import re
            match = re.search(r'```(?:python|makefile|make)?\n(.*?)\n```', content, re.DOTALL)
            if match:
                return match.group(1)
            lines = content.split('\n')
            lines = [l for l in lines if not l.strip().startswith('```')]
            return '\n'.join(lines)
        return content


# ====================================================================== #
#  SHARED TEMPLATES (non-AI-generated sandbox files)
# ====================================================================== #

REQUIREMENTS_TXT = """\
django>=4.2
djangorestframework>=3.14
djangorestframework-simplejwt>=5.3
msgspec>=0.18
pydantic>=2.0
pydantic-ai
claude-on-django
pytest>=7.0
pytest-django>=4.5
pytest-asyncio
"""

README_MD = """\
# Claude-on-Django Sandbox

Full-featured Task Management API with JWT/OAuth authentication.
Generated by `claude-on-django` AI agents.

## Features
- User registration and profiles
- JWT authentication (SimpleJWT)
- OAuth login (Google, Apple)
- Project CRUD with owner isolation
- Task CRUD with filtering (status, priority, assignee)
- Task assignment and completion endpoints
- Full unit tests (models, services)
- Full integration tests (all API endpoints)
- Pagination support

## Setup
```bash
pip install -r requirements.txt
python manage.py makemigrations app
python manage.py migrate
python manage.py test app
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register/ | User registration |
| POST | /api/auth/login/ | JWT login |
| POST | /api/auth/oauth/ | OAuth login (Google/Apple) |
| POST | /api/auth/refresh/ | Refresh JWT token |
| GET/PATCH | /api/auth/profile/ | User profile |
| GET/POST | /api/projects/ | List/Create projects |
| GET/PUT/PATCH/DELETE | /api/projects/{id}/ | Project detail |
| GET/POST | /api/tasks/ | List/Create tasks |
| GET/PUT/PATCH/DELETE | /api/tasks/{id}/ | Task detail |
| PATCH | /api/tasks/{id}/assign/ | Assign task |
| PATCH | /api/tasks/{id}/complete/ | Complete task |

## Testing
```bash
python manage.py test app -v 2
```
"""

SANDBOX_MAKEFILE = """\
VENV_PYTHON ?= python3

.PHONY: help install migrate test run superuser clean

help:
\t@echo "Available targets:"
\t@echo "  install    - Install dependencies"
\t@echo "  migrate    - Run migrations"
\t@echo "  test       - Run tests"
\t@echo "  run        - Start development server"
\t@echo "  superuser  - Create superuser"
\t@echo "  clean      - Remove database and cache"

install:
\tpip install -r requirements.txt

migrate:
\t$(VENV_PYTHON) manage.py makemigrations app
\t$(VENV_PYTHON) manage.py migrate

test:
\t$(VENV_PYTHON) manage.py test app -v 2

run:
\t$(VENV_PYTHON) manage.py runserver

superuser:
\t$(VENV_PYTHON) manage.py createsuperuser

clean:
\trm -f db.sqlite3
\tfind . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
"""
