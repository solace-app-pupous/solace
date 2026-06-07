"""
SOLACE — Wellness URL Routes
Breathing, Self-Care, Greetings, Affirmations
"""
from django.urls import path
from . import views
from . import selfcare_views

app_name = 'wellness'

urlpatterns = [
    # --- Breathing Techniques ---
    path('breathing/techniques/', views.BreathingTechniqueListView.as_view(), name='techniques'),
    path('breathing/techniques/<int:pk>/', views.BreathingTechniqueDetailView.as_view(), name='technique-detail'),

    # --- Breathing Sessions ---
    path('breathing/sessions/', views.BreathingSessionCreateView.as_view(), name='session-create'),
    path('breathing/sessions/history/', views.BreathingSessionHistoryView.as_view(), name='session-history'),
    path('breathing/stats/', views.breathing_stats, name='breathing-stats'),

    # --- Courtesy Greetings & Reminders ---
    path('greeting/', views.welcome_greeting, name='greeting'),
    path('affirmation/', views.daily_affirmation, name='affirmation'),
    path('quote/', views.motivational_quote, name='quote'),
    path('nudge/', views.gentle_nudge, name='nudge'),
    path('encouragement/', views.encouragement, name='encouragement'),
    path('daily-bundle/', views.daily_bundle, name='daily-bundle'),

    # --- Self-Care Tracker (Ch 1.13) ---
    path('selfcare/today/', selfcare_views.today_selfcare, name='selfcare-today'),
    path('selfcare/history/', selfcare_views.selfcare_history, name='selfcare-history'),
    path('selfcare/stats/', selfcare_views.selfcare_stats, name='selfcare-stats'),
    path('selfcare/weekly/', selfcare_views.selfcare_weekly, name='selfcare-weekly'),
]