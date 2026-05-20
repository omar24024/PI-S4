"""
FakeGuard - Détection de Fake News et Contenus Nocifs
Configuration principale Django
"""

import os
from pathlib import Path
from datetime import timedelta
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('DJANGO_SECRET_KEY')


DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# Applications installées
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Packages tiers
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_filters',
    # Applications du projet
    'authentication',
    'content_analysis',
    'facebook_collector',
    'ai_engine',
    'dashboard',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'fakeguard.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'fakeguard.wsgi.application'

# ============================================================
# BASE DE DONNÉES (MySQL WampServer ou SQLite en local)
# ============================================================
USE_SQLITE = config('USE_SQLITE', default=False, cast=bool)

if USE_SQLITE:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': 'fakeguard_db',
            'USER': 'root',
            'PASSWORD': '',           # Mot de passe WampServer (vide par défaut)
            'HOST': '127.0.0.1',
            'PORT': '3306',
            'OPTIONS': {
                'charset': 'utf8mb4',
                'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }

# ============================================================
# AUTHENTIFICATION JWT
# ============================================================
AUTH_USER_MODEL = 'authentication.AdminUser'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=8),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ============================================================
# CORS - Autoriser le frontend React
# ============================================================
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]
CORS_ALLOW_CREDENTIALS = True

# ============================================================
# APIFY - Configuration API
# ============================================================
APIFY_API_TOKEN = os.environ.get('APIFY_API_TOKEN', 'YOUR_APIFY_TOKEN_HERE')
APIFY_BASE_URL = 'https://api.apify.com/v2'

# Acteurs Apify recommandés
APIFY_FACEBOOK_SCRAPER = 'apify/facebook-posts-scraper'
APIFY_FACEBOOK_COMMENTS = 'apify/facebook-comments-scraper'
APIFY_FACEBOOK_PAGES = 'apify/facebook-pages-scraper'

# ============================================================
# MODÈLES IA - Configuration
# ============================================================
AI_MODELS_DIR = BASE_DIR / 'ai_models'
DATASETS_DIR = BASE_DIR.parent / 'datasets'

# Modèle multilingue principal (français + arabe)
PRIMARY_NLP_MODEL = 'CAMeL-Lab/bert-base-arabic-camelbert-mix'
MULTILINGUAL_MODEL = 'xlm-roberta-base'
FRENCH_MODEL = 'camembert-base'

# Seuils de détection
CONFIDENCE_THRESHOLD = 0.65
HIGH_CONFIDENCE_THRESHOLD = 0.85

# Catégories de contenu nocif
CONTENT_CATEGORIES = {
    'fake_news': 'Fake News',
    'hate_speech': 'Discours de Haine',
    'cyberbullying': 'Cyberharcèlement',
    'disinformation': 'Désinformation',
    'dangerous_content': 'Contenu Dangereux',
    'safe': 'Contenu Sûr',
}

# ============================================================
# FICHIERS STATIQUES ET MÉDIAS
# ============================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ============================================================
# INTERNATIONALISATION
# ============================================================
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Nouakchott'
USE_I18N = True
USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============================================================
# LOGS
# ============================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name}: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'fakeguard.log',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'ai_engine': {'handlers': ['console', 'file'], 'level': 'DEBUG'},
        'facebook_collector': {'handlers': ['console', 'file'], 'level': 'DEBUG'},
    },
}
