"""FakeGuard - URLs Dashboard"""
from django.urls import path
from . import views

urlpatterns = [
    path('stats/', views.dashboard_stats, name='dashboard_stats'),
    path('timeline/', views.timeline_data, name='timeline_data'),
    path('contents/', views.contents_list, name='contents_list'),
    path('contents/<int:content_id>/', views.content_detail, name='content_detail'),
]
