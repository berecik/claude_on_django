import os
import sys
import asyncio
from django.core.management.base import BaseCommand
from claude_on_django.orchestrator.swarm import SwarmOrchestrator


class Command(BaseCommand):
    help = 'Generates a complete sandbox project with CRUD, Users, JWT, OAuth, unit and integration tests.'

    def add_arguments(self, parser):
        parser.add_argument('--path', type=str, help='Path where to generate the sandbox', default='examples/sandbox')

    def handle(self, *args, **options):
        path = options['path']
        self.stdout.write(f"Generating sandbox at {path} using Claude agents...")

        # Create directory structure
        dirs = [
            os.path.join(path, 'app'),
            os.path.join(path, 'app', 'migrations'),
            os.path.join(path, 'app', 'services'),
            os.path.join(path, 'app', 'tests'),
        ]
        for d in dirs:
            os.makedirs(d, exist_ok=True)

        asyncio.run(self._generate(path))
        self.stdout.write(self.style.SUCCESS("Sandbox generation complete."))

    async def _generate(self, path: str):
        orchestrator = SwarmOrchestrator()

        # --- 1. manage.py ---
        self.stdout.write("Generating manage.py...")
        manage_py = self._clean(await orchestrator.run_task(
            """Generate a Django manage.py file. Settings module is 'app.settings'.
It MUST add the parent directory to sys.path so 'claude_on_django' can be found.
Use: sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
No extra text, just the Python code.""",
            'architect'
        ))
        self._write(os.path.join(path, 'manage.py'), manage_py)

        # --- 2. __init__.py stubs ---
        for init in ['app/__init__.py', 'app/migrations/__init__.py',
                      'app/services/__init__.py', 'app/tests/__init__.py']:
            self._write(os.path.join(path, init), "")

        # --- 3. settings.py ---
        self.stdout.write("Generating settings.py...")
        settings = self._clean(await orchestrator.run_task(
            """Generate a Django settings.py for a sandbox project. It MUST include:
- SECRET_KEY (generate a random one)
- DEBUG = True
- ALLOWED_HOSTS = ['*']
- INSTALLED_APPS with: 'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
  'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles',
  'rest_framework', 'claude_on_django', 'app'
- REST_FRAMEWORK config with:
  DEFAULT_AUTHENTICATION_CLASSES: ['rest_framework_simplejwt.authentication.JWTAuthentication']
  DEFAULT_PERMISSION_CLASSES: ['rest_framework.permissions.IsAuthenticated']
  DEFAULT_PAGINATION_CLASS: 'rest_framework.pagination.PageNumberPagination'
  PAGE_SIZE: 20
  TEST_REQUEST_DEFAULT_FORMAT: 'json'
- SIMPLE_JWT config with ACCESS_TOKEN_LIFETIME = timedelta(minutes=30), REFRESH_TOKEN_LIFETIME = timedelta(days=7)
- DATABASES with sqlite3 at BASE_DIR / 'db.sqlite3'
- AUTH_USER_MODEL = 'auth.User' (use default Django user)
- Standard MIDDLEWARE including SessionMiddleware, AuthenticationMiddleware
- ROOT_URLCONF = 'app.urls'
- STATIC_URL = '/static/'
- DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
No extra text, just the Python code.""",
            'architect'
        ))
        self._write(os.path.join(path, 'app', 'settings.py'), settings)

        # --- 4. models.py ---
        self.stdout.write("Generating models.py with User profile, Project, Task...")
        models = self._clean(await orchestrator.run_task(
            """Generate Django models for a Task management system in a file 'app/models.py'.
Include these models:

1. UserProfile:
   - user = OneToOneField(settings.AUTH_USER_MODEL, on_delete=CASCADE, related_name='profile')
   - bio = TextField(blank=True, default='')
   - avatar_url = URLField(blank=True, default='')
   - oauth_provider = CharField(max_length=50, blank=True, default='') # 'google', 'apple', ''
   - oauth_uid = CharField(max_length=255, blank=True, default='')
   - created_at = DateTimeField(auto_now_add=True)
   - updated_at = DateTimeField(auto_now=True)
   - __str__ returns user.username

2. Project:
   - owner = ForeignKey(settings.AUTH_USER_MODEL, on_delete=CASCADE, related_name='projects')
   - name = CharField(max_length=255)
   - description = TextField(blank=True, default='')
   - is_active = BooleanField(default=True)
   - created_at = DateTimeField(auto_now_add=True)
   - updated_at = DateTimeField(auto_now=True)
   - class Meta: ordering = ['-created_at']
   - __str__ returns name

3. Task:
   - project = ForeignKey(Project, on_delete=CASCADE, related_name='tasks')
   - assignee = ForeignKey(settings.AUTH_USER_MODEL, on_delete=SET_NULL, null=True, blank=True, related_name='assigned_tasks')
   - title = CharField(max_length=255)
   - description = TextField(blank=True, default='')
   - priority = CharField with choices: LOW, MEDIUM, HIGH, CRITICAL (default MEDIUM)
   - status = CharField with choices: TODO, IN_PROGRESS, REVIEW, DONE (default TODO)
   - due_date = DateField(null=True, blank=True)
   - is_completed = BooleanField(default=False)
   - created_at = DateTimeField(auto_now_add=True)
   - updated_at = DateTimeField(auto_now=True)
   - class Meta: ordering = ['-priority', '-created_at']
   - __str__ returns title

Also add a post_save signal to auto-create UserProfile when User is created.

Import from django.conf import settings, use settings.AUTH_USER_MODEL for foreign keys.
No extra text, just the Python code.""",
            'modeler'
        ))
        self._write(os.path.join(path, 'app', 'models.py'), models)

        # --- 5. serializers.py ---
        self.stdout.write("Generating serializers.py...")
        serializers = self._clean(await orchestrator.run_task(
            f"""Generate Django REST Framework serializers for the Task management system in 'app/serializers.py'.
Include:

1. UserSerializer:
   - Fields: id, username, email, first_name, last_name
   - Read-only: id

2. UserProfileSerializer:
   - Fields: id, user (nested UserSerializer, read_only), bio, avatar_url, oauth_provider, created_at, updated_at
   - Read-only: id, created_at, updated_at, oauth_provider, oauth_uid

3. UserRegistrationSerializer:
   - Fields: username, email, password, password_confirm, first_name, last_name
   - password and password_confirm are write_only
   - Validate passwords match
   - create() method: creates User with set_password, returns user

4. ProjectSerializer:
   - Fields: id, owner (nested UserSerializer, read_only), name, description, is_active, task_count, created_at, updated_at
   - Read-only: id, owner, created_at, updated_at
   - task_count = SerializerMethodField (returns project.tasks.count())
   - create() sets owner from request.user

5. TaskSerializer:
   - Fields: id, project, assignee (PrimaryKeyRelatedField, allow_null), title, description, priority, status, due_date, is_completed, created_at, updated_at
   - Read-only: id, created_at, updated_at

6. TaskDetailSerializer(TaskSerializer):
   - Overrides: assignee as nested UserSerializer (read_only), project as nested ProjectSerializer (read_only)

7. OAuthLoginSerializer:
   - Fields: provider (CharField), access_token (CharField)
   - validate_provider: must be in ['google', 'apple']

Import from rest_framework import serializers.
Import User from django.contrib.auth.models.
Import UserProfile, Project, Task from .models.
No extra text, just the Python code.

Context models for reference:
{models}""",
            'api_specialist'
        ))
        self._write(os.path.join(path, 'app', 'serializers.py'), serializers)

        # --- 6. services/auth_service.py ---
        self.stdout.write("Generating auth service...")
        auth_service = self._clean(await orchestrator.run_task(
            f"""Generate a Django authentication service in 'app/services/auth_service.py'.
Include:

class AuthService:
    @staticmethod
    def register_user(username, email, password, first_name='', last_name=''):
        '''Register a new user and return the user instance.'''
        - Use User.objects.create_user()
        - UserProfile is auto-created via signal
        - Return user

    @staticmethod
    def authenticate_user(username, password):
        '''Authenticate user and return (user, tokens) tuple or raise AuthenticationFailed.'''
        - Use django.contrib.auth.authenticate()
        - If authenticated, generate JWT tokens using RefreshToken.for_user(user)
        - Return (user, {{'access': str(refresh.access_token), 'refresh': str(refresh)}})
        - Raise rest_framework.exceptions.AuthenticationFailed on failure

    @staticmethod
    def oauth_login(provider, access_token):
        '''Handle OAuth login/registration. Returns (user, tokens, created).'''
        - For demo: decode a mock payload from access_token (in production would verify with provider)
        - Use a helper _get_or_create_oauth_user(provider, token_data)
        - Generate JWT tokens
        - Return (user, tokens, created)

    @staticmethod
    def _get_or_create_oauth_user(provider, token_data):
        '''Get or create user from OAuth data.'''
        - Try to find UserProfile by oauth_provider and oauth_uid
        - If found, return profile.user
        - Otherwise create new User and update their profile with oauth fields
        - Return user

    @staticmethod
    def refresh_tokens(refresh_token_str):
        '''Refresh JWT tokens. Returns new access token.'''
        - Use RefreshToken(refresh_token_str)
        - Return {{'access': str(refresh.access_token)}}

Import User from django.contrib.auth.models.
Import RefreshToken from rest_framework_simplejwt.tokens.
Import AuthenticationFailed from rest_framework.exceptions.
Import UserProfile from app.models (use relative import: from ..models import UserProfile).
No extra text, just the Python code.

Context:
{models}""",
            'services'
        ))
        self._write(os.path.join(path, 'app', 'services', 'auth_service.py'), auth_service)

        # --- 7. views.py ---
        self.stdout.write("Generating views.py with full CRUD viewsets...")
        views = self._clean(await orchestrator.run_task(
            f"""Generate Django REST Framework views in 'app/views.py'.
Include:

1. RegisterView(generics.CreateAPIView):
   - serializer_class = UserRegistrationSerializer
   - permission_classes = [AllowAny]
   - POST creates user via AuthService.register_user(), returns tokens

2. LoginView(APIView):
   - permission_classes = [AllowAny]
   - POST: takes username+password, calls AuthService.authenticate_user()
   - Returns user data + tokens

3. OAuthLoginView(APIView):
   - permission_classes = [AllowAny]
   - POST: takes provider+access_token via OAuthLoginSerializer
   - Calls AuthService.oauth_login()
   - Returns user data + tokens + created flag

4. RefreshTokenView(APIView):
   - permission_classes = [AllowAny]
   - POST: takes refresh token, calls AuthService.refresh_tokens()

5. UserProfileView(generics.RetrieveUpdateAPIView):
   - serializer_class = UserProfileSerializer
   - permission_classes = [IsAuthenticated]
   - get_object returns request.user.profile

6. ProjectViewSet(viewsets.ModelViewSet):
   - serializer_class = ProjectSerializer
   - permission_classes = [IsAuthenticated]
   - get_queryset: returns only projects owned by request.user
   - perform_create: sets owner=request.user

7. TaskViewSet(viewsets.ModelViewSet):
   - permission_classes = [IsAuthenticated]
   - get_serializer_class: returns TaskDetailSerializer for retrieve, TaskSerializer otherwise
   - get_queryset: returns tasks from user's projects, supports filtering by:
     - project_id (query param)
     - status (query param)
     - priority (query param)
     - assignee (query param)
   - perform_create: validates project belongs to user

8. TaskAssignView(APIView):
   - permission_classes = [IsAuthenticated]
   - PATCH: assigns task to a user (task_id in URL, user_id in body)
   - Validates task belongs to user's project

9. TaskCompleteView(APIView):
   - permission_classes = [IsAuthenticated]
   - PATCH: marks task as completed (sets is_completed=True, status='DONE')

Import all needed classes from rest_framework.
Import serializers from .serializers.
Import models from .models.
Import AuthService from .services.auth_service.
No extra text, just the Python code.

Context:
Serializers: {serializers}
Models: {models}""",
            'api_specialist'
        ))
        self._write(os.path.join(path, 'app', 'views.py'), views)

        # --- 8. urls.py ---
        self.stdout.write("Generating urls.py...")
        urls = self._clean(await orchestrator.run_task(
            f"""Generate Django URL configuration in 'app/urls.py'.
Include:

- Use DefaultRouter from rest_framework.routers
- Register ProjectViewSet at 'api/projects'
- Register TaskViewSet at 'api/tasks'

urlpatterns with:
- path('', include(router.urls))
- path('api/auth/register/', RegisterView.as_view(), name='register')
- path('api/auth/login/', LoginView.as_view(), name='login')
- path('api/auth/oauth/', OAuthLoginView.as_view(), name='oauth-login')
- path('api/auth/refresh/', RefreshTokenView.as_view(), name='token-refresh')
- path('api/auth/profile/', UserProfileView.as_view(), name='user-profile')
- path('api/tasks/<int:pk>/assign/', TaskAssignView.as_view(), name='task-assign')
- path('api/tasks/<int:pk>/complete/', TaskCompleteView.as_view(), name='task-complete')

Import all views from .views.
No extra text, just the Python code.

Context views: {views}""",
            'architect'
        ))
        self._write(os.path.join(path, 'app', 'urls.py'), urls)

        # --- 9. Unit Tests ---
        self.stdout.write("Generating unit tests...")
        unit_tests = self._clean(await orchestrator.run_task(
            f"""Generate comprehensive Django unit tests in 'app/tests/test_models.py'.
Use django.test.TestCase. Import User from django.contrib.auth.models.

Test classes:

1. UserProfileModelTest:
   - test_profile_auto_created: create User, assert profile exists
   - test_profile_str: assert str(profile) == username
   - test_profile_fields_defaults: bio='', avatar_url='', oauth_provider=''

2. ProjectModelTest:
   - setUp: create test user
   - test_create_project: create project, assert fields
   - test_project_str: assert str == project name
   - test_project_ordering: create 2 projects, assert newest first
   - test_project_owner_cascade: delete user, assert projects deleted
   - test_project_is_active_default: assert True

3. TaskModelTest:
   - setUp: create user + project
   - test_create_task: create task with all fields, assert values
   - test_task_str: assert str == title
   - test_task_default_priority: assert MEDIUM
   - test_task_default_status: assert TODO
   - test_task_is_completed_default: assert False
   - test_task_project_cascade: delete project, assert tasks deleted
   - test_task_assignee_set_null: delete assignee, assert task.assignee is None
   - test_task_priority_choices: test all 4 priorities are valid
   - test_task_status_choices: test all 4 statuses are valid

4. AuthServiceTest:
   - test_register_user: register, assert user created with correct fields
   - test_authenticate_user_success: register then authenticate, assert tokens returned
   - test_authenticate_user_failure: authenticate with wrong password, assert AuthenticationFailed
   - test_oauth_login_creates_user: call oauth_login, assert user and profile created
   - test_oauth_login_existing_user: create oauth user, call again, assert same user returned
   - test_refresh_tokens: authenticate, use refresh token, assert new access token

Import AuthService from app.services.auth_service.
Import AuthenticationFailed from rest_framework.exceptions.
No extra text, just the Python code.

Context:
Models: {models}
Auth Service: {auth_service}""",
            'qa_engineer'
        ))
        self._write(os.path.join(path, 'app', 'tests', 'test_models.py'), unit_tests)

        # --- 10. Integration Tests ---
        self.stdout.write("Generating integration tests for all API endpoints...")
        integration_tests = self._clean(await orchestrator.run_task(
            f"""Generate comprehensive Django REST Framework integration tests in 'app/tests/test_api.py'.
Use rest_framework.test.APITestCase and APIClient. Use reverse() for URL resolution.
Every endpoint must be covered.

Test classes:

1. AuthenticationAPITest:
   - setUp: create APIClient
   - test_register_success: POST /api/auth/register/ with valid data, assert 201, tokens in response
   - test_register_duplicate_username: register twice, assert 400
   - test_register_password_mismatch: mismatched passwords, assert 400
   - test_login_success: register then login, assert 200, tokens in response
   - test_login_invalid_credentials: login with wrong password, assert 401
   - test_oauth_login_google: POST /api/auth/oauth/ with provider='google', assert 200/201
   - test_oauth_login_invalid_provider: provider='facebook', assert 400
   - test_token_refresh: login, use refresh token, assert 200, new access token

2. UserProfileAPITest:
   - setUp: create user, authenticate with JWT
   - test_get_profile: GET /api/auth/profile/, assert 200, correct fields
   - test_update_profile: PATCH /api/auth/profile/ with bio, assert 200
   - test_profile_unauthenticated: GET without token, assert 401

3. ProjectCRUDAPITest:
   - setUp: create user, authenticate
   - test_create_project: POST /api/projects/, assert 201
   - test_list_projects: create 3 projects, GET /api/projects/, assert 200 with 3 results
   - test_get_project: GET /api/projects/{{id}}/, assert 200
   - test_update_project: PUT /api/projects/{{id}}/, assert 200
   - test_partial_update_project: PATCH /api/projects/{{id}}/, assert 200
   - test_delete_project: DELETE /api/projects/{{id}}/, assert 204
   - test_project_isolation: create second user with projects, first user can't see them
   - test_create_project_unauthenticated: assert 401

4. TaskCRUDAPITest:
   - setUp: create user, project, authenticate
   - test_create_task: POST /api/tasks/ with project id, assert 201
   - test_list_tasks: create 3 tasks, GET /api/tasks/, assert 200
   - test_get_task_detail: GET /api/tasks/{{id}}/, assert 200 with nested serializer
   - test_update_task: PUT /api/tasks/{{id}}/, assert 200
   - test_partial_update_task: PATCH /api/tasks/{{id}}/, assert 200
   - test_delete_task: DELETE /api/tasks/{{id}}/, assert 204
   - test_filter_tasks_by_status: create tasks with different statuses, filter, assert correct count
   - test_filter_tasks_by_priority: filter by priority, assert correct count
   - test_filter_tasks_by_project: filter by project_id, assert correct count
   - test_assign_task: PATCH /api/tasks/{{id}}/assign/ with user_id
   - test_complete_task: PATCH /api/tasks/{{id}}/complete/, assert is_completed=True, status='DONE'
   - test_task_isolation: second user can't see first user's tasks

5. PaginationAPITest:
   - setUp: create user, project, authenticate
   - test_project_pagination: create 25 projects, assert paginated response
   - test_task_pagination: create 25 tasks, assert paginated response

Use self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {{access_token}}') for JWT auth.
For registration: POST with username, email, password, password_confirm.
For login: POST with username, password.
Use reverse('project-list'), reverse('project-detail', kwargs={{'pk': id}}), etc.
No extra text, just the Python code.

Context:
Views: {views}
URLs: {urls}
Serializers: {serializers}
Models: {models}""",
            'qa_engineer'
        ))
        self._write(os.path.join(path, 'app', 'tests', 'test_api.py'), integration_tests)

        # --- 11. conftest.py ---
        self.stdout.write("Generating conftest.py...")
        conftest = self._clean(await orchestrator.run_task(
            """Generate a pytest conftest.py for a Django sandbox project.
Include:
- import pytest
- import django from django.conf import settings
- A pytest fixture 'api_client' that returns rest_framework.test.APIClient()
- A pytest fixture 'create_user' that is a factory function creating users with User.objects.create_user()
- A pytest fixture 'auth_client' that creates a user, gets JWT tokens, and returns authenticated APIClient
- pytest_configure that sets DJANGO_SETTINGS_MODULE='app.settings'

No extra text, just the Python code.""",
            'qa_engineer'
        ))
        self._write(os.path.join(path, 'conftest.py'), conftest)

        # --- 12. requirements.txt ---
        self.stdout.write("Generating requirements.txt...")
        self._write(os.path.join(path, 'requirements.txt'),
                     "django>=4.2\n"
                     "djangorestframework>=3.14\n"
                     "djangorestframework-simplejwt>=5.3\n"
                     "msgspec>=0.18\n"
                     "pydantic>=2.0\n"
                     "pydantic-ai\n"
                     "claude-on-django\n"
                     "pytest>=7.0\n"
                     "pytest-django>=4.5\n"
                     "pytest-asyncio\n")
        self.stdout.write(self.style.SUCCESS("Created requirements.txt"))

        # --- 13. README.md ---
        self.stdout.write("Generating README.md...")
        readme = await orchestrator.run_task(
            """Generate a README.md for a Django sandbox project that is a testbed for 'claude-on-django'.
Include sections:
- Title: Claude-on-Django Sandbox
- Overview: Full-featured Task Management API with JWT/OAuth authentication
- Features: CRUD for Projects and Tasks, User registration, JWT auth, OAuth login, comprehensive tests
- Setup: pip install -r requirements.txt, python manage.py migrate, python manage.py test
- API Endpoints table listing all endpoints with methods
- Testing: python manage.py test app (unit + integration)
Keep it concise.""",
            'architect'
        )
        self._write(os.path.join(path, 'README.md'), readme)

        # --- 14. Makefile ---
        self.stdout.write("Generating sandbox Makefile...")
        makefile = self._clean(await orchestrator.run_task(
            """Generate a Makefile for a Django sandbox project.
Targets:
- help: show available targets
- install: pip install -r requirements.txt
- migrate: python manage.py makemigrations app && python manage.py migrate
- test: python manage.py test app
- run: python manage.py runserver
- superuser: python manage.py createsuperuser
- clean: rm -f db.sqlite3, remove __pycache__ dirs
Use PYTHON ?= python3 variable. Add .PHONY.
No extra text, just the Makefile code.""",
            'devops'
        ))
        self._write(os.path.join(path, 'Makefile'), makefile)

    def _write(self, filepath: str, content: str):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            f.write(content)
        name = os.path.basename(filepath)
        self.stdout.write(self.style.SUCCESS(f"Created {name}"))

    def _clean(self, content: str) -> str:
        """Remove markdown code blocks if present."""
        if "```" in content:
            import re
            match = re.search(r'```(?:python|makefile|make)?\n(.*?)\n```', content, re.DOTALL)
            if match:
                return match.group(1)
            lines = content.split('\n')
            lines = [line for line in lines if not line.strip().startswith('```')]
            return '\n'.join(lines)
        return content
