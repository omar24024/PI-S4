"""FakeGuard - URLs AI Engine"""
from django.urls import path
from . import views

urlpatterns = [
    path('analyze/', views.analyze_single_content, name='analyze_content'),
    path('analyze-text/', views.analyze_text_direct, name='analyze_text'),
    path('batch-analyze/', views.batch_analyze, name='batch_analyze'),
    path('validate/<int:analysis_id>/', views.validate_analysis, name='validate_analysis'),
]
