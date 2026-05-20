"""FakeGuard - App configs"""
from django.apps import AppConfig

class ContentAnalysisConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'content_analysis'
    verbose_name = 'Analyse de Contenus'

class FacebookCollectorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'facebook_collector'
    verbose_name = 'Collecteur Facebook'

class AiEngineConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ai_engine'
    verbose_name = 'Moteur IA'

class DashboardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dashboard'
    verbose_name = 'Tableau de Bord'
