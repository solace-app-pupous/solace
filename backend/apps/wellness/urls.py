"""
SOLACE — Wellness URL Routes
Breathing exercises and self-care
"""
from django.urls import path
from . import views

app_name = 'wellness'

urlpatterns = [
    # --- Breathing Techniques ---
    path('breathing/techniques/', views.BreathingTechniqueListView.as_view(), name='techniques'),
    path('breathing/techniques/<int:pk>/', views.BreathingTechniqueDetailView.as_view(), name='technique-detail'),

    # --- Breathing Sessions ---
    path('breathing/sessions/', views.BreathingSessionCreateView.as_view(), name='session-create'),
    path('breathing/sessions/history/', views.BreathingSessionHistoryView.as_view(), name='session-history'),
    path('breathing/stats/', views.breathing_stats, name='breathing-stats'),
]