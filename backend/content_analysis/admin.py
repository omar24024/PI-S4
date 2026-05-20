"""FakeGuard - Admin pour les modèles de contenu"""
from django.contrib import admin
from .models import CollectedContent, AnalysisResult, Category, CollectionJob, ContentComment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['key', 'name', 'severity', 'is_active']
    list_filter = ['severity', 'is_active']


@admin.register(CollectedContent)
class CollectedContentAdmin(admin.ModelAdmin):
    list_display = ['id', 'platform', 'account_name', 'content_type', 'link_status', 'collected_at']
    list_filter = ['platform', 'content_type', 'link_status', 'original_language']
    search_fields = ['text_content', 'account_name', 'search_keywords']
    ordering = ['-collected_at']
    readonly_fields = ['collected_at', 'raw_data']


@admin.register(AnalysisResult)
class AnalysisResultAdmin(admin.ModelAdmin):
    list_display = ['id', 'content', 'predicted_category', 'confidence_score', 'status', 'human_validation', 'is_flagged']
    list_filter = ['status', 'human_validation', 'is_flagged', 'predicted_category']
    search_fields = ['content__text_content', 'content__account_name']
    ordering = ['-analyzed_at']
    readonly_fields = ['analyzed_at', 'scores_breakdown', 'detected_keywords']


@admin.register(CollectionJob)
class CollectionJobAdmin(admin.ModelAdmin):
    list_display = ['id', 'platform', 'status', 'posts_collected', 'started_by', 'started_at']
    list_filter = ['status', 'platform']
    ordering = ['-started_at']
