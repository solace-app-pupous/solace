"""
SOLACE — Journal & Diary URL Routes
"""
from django.urls import path
from . import views

app_name = 'journals'

urlpatterns = [
    # --- CRUD ---
    path('', views.JournalCreateView.as_view(), name='create'),
    path('list/', views.JournalListView.as_view(), name='list'),
    path('<int:pk>/', views.JournalDetailView.as_view(), name='detail'),
    path('<int:pk>/update/', views.JournalUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.JournalDeleteView.as_view(), name='delete'),

    # --- Favorites ---
    path('favorites/', views.JournalFavoritesView.as_view(), name='favorites'),
    path('<int:pk>/favorite/', views.toggle_favorite, name='toggle-favorite'),

    # --- Stats ---
    path('stats/', views.journal_stats, name='stats'),
]