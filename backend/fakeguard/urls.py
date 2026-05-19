"""
FakeGuard - Routage principal des URLs
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    # Administration Django
    path('admin/', admin.site.urls),

    # API v1 - Authentication
    path('api/v1/auth/', include('authentication.urls')),

    # API v1 - Collecte Facebook via Apify
    path('api/v1/collector/', include('facebook_collector.urls')),

    # API v1 - Analyse IA
    path('api/v1/analysis/', include('content_analysis.urls')),

    # API v1 - Moteur IA
    path('api/v1/ai/', include('ai_engine.urls')),

    # API v1 - Dashboard et statistiques
    path('api/v1/dashboard/', include('dashboard.urls')),

    # Rafraîchissement du token JWT
    path('api/v1/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

# Fichiers médias en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
