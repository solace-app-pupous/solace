"""
SOLACE — Main URL Configuration
Mental Health Companion for PUP-OUS Students
Phase 1 Complete — 15 Chapters, 62+ API Endpoints
"""
from .dashboard_views import dashboard, admin_dashboard
from django.contrib import admin
from django.urls import path, include
from .api_views import api_root, health_check, version_info, endpoint_list
from .dashboard_views import dashboard

urlpatterns = [
    path('admin/', admin.site.urls),

    # API System
    path('api/', api_root, name='api-root'),
    path('api/health/', health_check, name='health-check'),
    path('api/version/', version_info, name='version-info'),
    path('api/endpoints/', endpoint_list, name='endpoint-list'),

    # Dashboard
    path('api/dashboard/', dashboard, name='dashboard'),
    path('api/admin/dashboard/', admin_dashboard, name='admin-dashboard'),  # Admin-specific dashboard endpoint

    # API Modules
    path('api/auth/', include('apps.accounts.urls')),
    path('api/moods/', include('apps.moods.urls')),
    path('api/journals/', include('apps.journals.urls')),
    path('api/wellness/', include('apps.wellness.urls')),
    path('api/emergency/', include('apps.emergency.urls')),
    path('api/moderation/', include('apps.moderation.urls')),
]