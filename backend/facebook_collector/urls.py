"""FakeGuard - URLs Facebook Collector"""
from django.urls import path
from . import views

urlpatterns = [
    path('start/', views.start_collection, name='start_collection'),
    path('jobs/', views.collection_jobs_list, name='collection_jobs'),
    path('jobs/<int:job_id>/status/', views.job_status, name='job_status'),
    path('manual/', views.manual_content_entry, name='manual_entry'),
    path('verify-token/', views.verify_apify_token, name='verify_token'),
]
