"""
SOLACE — Moderation URL Routes
"""
from django.urls import path
from . import views

app_name = 'moderation'

urlpatterns = [
    path('check/', views.check_text, name='check'),
    path('clean/', views.clean_text, name='clean'),
    path('stats/', views.filter_stats, name='stats'),
    path('reload/', views.reload_filter, name='reload'),
]