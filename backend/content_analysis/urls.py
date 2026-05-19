"""FakeGuard - URLs Content Analysis"""
from django.urls import path
from dashboard import views as dashboard_views

urlpatterns = [
    path('contents/', dashboard_views.contents_list, name='analysis_contents'),
    path('contents/<int:content_id>/', dashboard_views.content_detail, name='analysis_detail'),
]
