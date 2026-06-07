"""
SOLACE — Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # API Routes
    path('api/auth/', include('apps.accounts.urls')),
    path('api/moods/', include('apps.moods.urls')),
    path('api/journals/', include('apps.journals.urls')),
    path('api/wellness/', include('apps.wellness.urls')),
    path('api/emergency/', include('apps.emergency.urls')),
    path('api/moderation/', include('apps.moderation.urls')),
]