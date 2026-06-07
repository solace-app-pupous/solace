"""
SOLACE — Mood Tracking Views
Check-in, history, analytics, and streaks
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Avg, Count
from django.db.models.functions import TruncDate
from datetime import timedelta

from .models import MoodEntry
from .serializers import MoodCheckInSerializer, MoodEntrySerializer


class MoodCheckInView(generics.CreateAPIView):
    """
    POST /api/moods/checkin/
    "How are you feeling today?" — Log a mood check-in.
    Users can check in multiple times per day.
    """
    serializer_class = MoodCheckInSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mood_entry = serializer.save()

        # Update user's last mood check-in timestamp
        user = request.user
        user.last_mood_checkin = timezone.now()
        user.save(update_fields=['last_mood_checkin'])

        return Response(
            {
                "message": "Thank you for checking in. Remember, every feeling is valid.",
                "mood": mood_entry.get_mood_display(),
                "intensity": mood_entry.intensity,
                "alias": user.alias,
            },
            status=status.HTTP_201_CREATED,
        )


class MoodHistoryView(generics.ListAPIView):
    """
    GET /api/moods/history/
    Get the user's mood history (paginated, newest first).
    Optional query params: ?days=7 (default 30)
    """
    serializer_class = MoodEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        days = int(self.request.query_params.get('days', 30))
        cutoff = timezone.now() - timedelta(days=days)
        return MoodEntry.objects.filter(
            user=self.request.user,
            created_at__gte=cutoff,
        )


class MoodTodayView(generics.ListAPIView):
    """
    GET /api/moods/today/
    Get today's mood entries for the current user.
    """
    serializer_class = MoodEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        today = timezone.localdate()
        return MoodEntry.objects.filter(
            user=self.request.user,
            created_at__date=today,
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_summary(request):
    """
    GET /api/moods/summary/?days=7
    Mood analytics summary for the specified period.
    Returns daily breakdown with dominant mood and average intensity.
    """
    days = int(request.query_params.get('days', 7))
    cutoff = timezone.now() - timedelta(days=days)

    entries = MoodEntry.objects.filter(
        user=request.user,
        created_at__gte=cutoff,
    )

    # Overall stats
    total = entries.count()
    if total == 0:
        return Response({
            "period_days": days,
            "total_entries": 0,
            "message": "No mood entries yet. How are you feeling today?",
        })

    avg_intensity = entries.aggregate(avg=Avg('intensity'))['avg']

    # Most frequent mood
    mood_counts = (
        entries.values('mood')
        .annotate(count=Count('mood'))
        .order_by('-count')
    )
    dominant_mood = mood_counts[0]['mood'] if mood_counts else None

    # Mood distribution
    mood_distribution = {
        item['mood']: item['count'] for item in mood_counts
    }

    # Daily breakdown
    daily = (
        entries.annotate(date=TruncDate('created_at'))
        .values('date')
        .annotate(
            count=Count('id'),
            avg_intensity=Avg('intensity'),
        )
        .order_by('-date')
    )

    # Streak calculation (consecutive days with check-ins)
    streak = 0
    check_date = timezone.localdate()
    while True:
        has_entry = entries.filter(created_at__date=check_date).exists()
        if has_entry:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    return Response({
        "period_days": days,
        "total_entries": total,
        "average_intensity": round(avg_intensity, 1),
        "dominant_mood": dominant_mood,
        "mood_distribution": mood_distribution,
        "current_streak": streak,
        "daily_breakdown": list(daily),
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_latest(request):
    """
    GET /api/moods/latest/
    Get the user's most recent mood entry.
    Useful for showing current mood on dashboard.
    """
    latest = MoodEntry.objects.filter(user=request.user).first()
    if not latest:
        return Response({
            "message": "You haven't checked in yet. How are you feeling?",
            "has_checked_in": False,
        })

    serializer = MoodEntrySerializer(latest)
    return Response({
        "has_checked_in": True,
        "latest": serializer.data,
    })