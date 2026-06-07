"""
SOLACE — Mood Tracking URL Routes (Enhanced)
"""
from django.urls import path
from . import views

app_name = 'moods'

urlpatterns = [
    # --- Core (Ch 1.4) ---
    path('checkin/', views.MoodCheckInView.as_view(), name='checkin'),
    path('today/', views.MoodTodayView.as_view(), name='today'),
    path('latest/', views.mood_latest, name='latest'),
    path('history/', views.MoodHistoryView.as_view(), name='history'),
    path('summary/', views.mood_summary, name='summary'),

    # --- Calendar & Trends (Ch 1.7) ---
    path('calendar/', views.mood_calendar, name='calendar'),
    path('trends/weekly/', views.mood_weekly_trends, name='weekly-trends'),
    path('trends/monthly/', views.mood_monthly_trends, name='monthly-trends'),
    path('patterns/', views.mood_patterns, name='patterns'),
]