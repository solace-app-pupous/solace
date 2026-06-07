"""
SOLACE — Wellness Views
Breathing exercises and session tracking
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg
from datetime import timedelta
from django.utils import timezone

from .models import BreathingTechnique, BreathingSession
from .serializers import (
    BreathingTechniqueSerializer,
    BreathingSessionCreateSerializer,
    BreathingSessionSerializer,
)


class BreathingTechniqueListView(generics.ListAPIView):
    """
    GET /api/wellness/breathing/techniques/
    List all available breathing techniques.
    Filterable by category and difficulty.
    """
    serializer_class = BreathingTechniqueSerializer
    permission_classes = [permissions.AllowAny]
    queryset = BreathingTechnique.objects.filter(is_active=True)

    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.query_params.get('category')
        difficulty = self.request.query_params.get('difficulty')
        if category:
            qs = qs.filter(category=category)
        if difficulty:
            qs = qs.filter(difficulty=difficulty)
        return qs


class BreathingTechniqueDetailView(generics.RetrieveAPIView):
    """
    GET /api/wellness/breathing/techniques/<id>/
    Get a single technique with full details.
    """
    serializer_class = BreathingTechniqueSerializer
    permission_classes = [permissions.AllowAny]
    queryset = BreathingTechnique.objects.filter(is_active=True)


class BreathingSessionCreateView(generics.CreateAPIView):
    """
    POST /api/wellness/breathing/sessions/
    Log a completed breathing session.
    """
    serializer_class = BreathingSessionCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        session = serializer.save()

        minutes = session.duration_seconds // 60
        seconds = session.duration_seconds % 60

        return Response(
            {
                "message": f"Beautiful. You just gave yourself {minutes}m {seconds}s of peace.",
                "technique": session.technique.name if session.technique else "Free Breathing",
                "cycles": session.cycles_completed,
                "duration": session.duration_display,
                "mood_before": session.mood_before,
                "mood_after": session.mood_after,
            },
            status=status.HTTP_201_CREATED,
        )


class BreathingSessionHistoryView(generics.ListAPIView):
    """
    GET /api/wellness/breathing/sessions/
    User's breathing session history.
    """
    serializer_class = BreathingSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        days = int(self.request.query_params.get('days', 30))
        cutoff = timezone.now() - timedelta(days=days)
        return BreathingSession.objects.filter(
            user=self.request.user,
            completed_at__gte=cutoff,
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def breathing_stats(request):
    """
    GET /api/wellness/breathing/stats/
    Breathing practice statistics.
    """
    sessions = BreathingSession.objects.filter(user=request.user)
    total = sessions.count()

    if total == 0:
        return Response({
            "total_sessions": 0,
            "message": "You haven't done any breathing exercises yet. Take a deep breath — it's a great start.",
        })

    stats = sessions.aggregate(
        total_seconds=Sum('duration_seconds'),
        total_cycles=Sum('cycles_completed'),
        avg_duration=Avg('duration_seconds'),
    )

    total_minutes = (stats['total_seconds'] or 0) / 60

    # Favorite technique
    fav = (
        sessions.exclude(technique=None)
        .values('technique__name', 'technique__emoji')
        .annotate(count=Count('id'))
        .order_by('-count')
        .first()
    )

    # Mood improvement tracking
    improved = 0
    total_with_moods = 0
    positive_moods = ['happy', 'calm', 'grateful', 'hopeful']
    negative_moods = ['sad', 'anxious', 'angry', 'lonely', 'frustrated', 'overwhelmed']

    for session in sessions.exclude(mood_before='').exclude(mood_after=''):
        total_with_moods += 1
        before_negative = session.mood_before in negative_moods
        after_positive = session.mood_after in positive_moods
        after_neutral = session.mood_after in ['neutral', 'calm']
        if before_negative and (after_positive or after_neutral):
            improved += 1

    # Streak
    streak = 0
    check_date = timezone.localdate()
    while True:
        has_session = sessions.filter(completed_at__date=check_date).exists()
        if has_session:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    return Response({
        "total_sessions": total,
        "total_minutes": round(total_minutes, 1),
        "total_cycles": stats['total_cycles'] or 0,
        "avg_session_seconds": round(stats['avg_duration'] or 0),
        "current_streak_days": streak,
        "favorite_technique": {
            "name": fav['technique__name'],
            "emoji": fav['technique__emoji'],
            "times_used": fav['count'],
        } if fav else None,
        "mood_improvement": {
            "sessions_with_mood": total_with_moods,
            "sessions_improved": improved,
            "improvement_rate": f"{round((improved / total_with_moods) * 100)}%" if total_with_moods > 0 else "N/A",
        },
    })