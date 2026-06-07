"""
SOLACE — Mood Tracking URL Routes
"""
from django.urls import path
from . import views

app_name = 'moods'

urlpatterns = [
    path('checkin/', views.MoodCheckInView.as_view(), name='checkin'),
    path('today/', views.MoodTodayView.as_view(), name='today'),
    path('latest/', views.mood_latest, name='latest'),
    path('history/', views.MoodHistoryView.as_view(), name='history'),
    path('summary/', views.mood_summary, name='summary'),
]