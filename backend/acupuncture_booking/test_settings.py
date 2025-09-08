"""
Test-specific Django settings
"""

from .settings import *

# Test-specific settings
TESTING = True

# Allow testserver for Django test client
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'backend-test', 'testserver']

# Use test database if DATABASE_URL is provided, otherwise in-memory SQLite
import os
if os.environ.get('DATABASE_URL'):
    # Use the provided test database
    pass  # Keep the original DATABASES setting from settings.py
else:
    # Use in-memory database for faster local tests
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    }

# Enable migrations for Docker tests, disable for local tests
import os
if not os.environ.get('DATABASE_URL'):
    # Disable migrations for faster local tests only
    class DisableMigrations:
        def __contains__(self, item):
            return True
        
        def __getitem__(self, item):
            return None

    MIGRATION_MODULES = DisableMigrations()

# Disable cache for tests
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

# Disable Celery for tests
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Faster password hashing for tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Disable logging during tests
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'null': {
            'class': 'logging.NullHandler',
        },
    },
    'root': {
        'handlers': ['null'],
    },
}

# Test-specific email backend
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Disable CSRF for API tests
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # Allow all for tests
    ],
}

# Disable CSRF middleware for tests
MIDDLEWARE = [m for m in MIDDLEWARE if 'CsrfViewMiddleware' not in m]

# Allow all origins for CORS in tests
CORS_ALLOW_ALL_ORIGINS = True