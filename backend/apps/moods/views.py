"""
SOLACE — Mood Tracking Views (Enhanced)
Check-in, history, calendar, trends, patterns, and analytics
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Avg, Count, Min, Max
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth, ExtractHour
from datetime import timedelta
from collections import Counter

from .models import MoodEntry
from .serializers import MoodCheckInSerializer, MoodEntrySerializer


# ============================================================
# EXISTING ENDPOINTS (from Ch 1.4)
# ============================================================

class MoodCheckInView(generics.CreateAPIView):
    """
    POST /api/moods/checkin/
    "How are you feeling today?"
    """
    serializer_class = MoodCheckInSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mood_entry = serializer.save()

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
    GET /api/moods/history/?days=30
    Mood history (paginated, newest first).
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
    Today's mood entries.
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
def mood_latest(request):
    """
    GET /api/moods/latest/
    Most recent mood entry (for dashboard).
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


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_summary(request):
    """
    GET /api/moods/summary/?days=7
    Mood analytics summary.
    """
    days = int(request.query_params.get('days', 7))
    cutoff = timezone.now() - timedelta(days=days)

    entries = MoodEntry.objects.filter(
        user=request.user,
        created_at__gte=cutoff,
    )

    total = entries.count()
    if total == 0:
        return Response({
            "period_days": days,
            "total_entries": 0,
            "message": "No mood entries yet. How are you feeling today?",
        })

    avg_intensity = entries.aggregate(avg=Avg('intensity'))['avg']

    mood_counts = (
        entries.values('mood')
        .annotate(count=Count('mood'))
        .order_by('-count')
    )
    dominant_mood = mood_counts[0]['mood'] if mood_counts else None

    mood_distribution = {
        item['mood']: item['count'] for item in mood_counts
    }

    daily = (
        entries.annotate(date=TruncDate('created_at'))
        .values('date')
        .annotate(
            count=Count('id'),
            avg_intensity=Avg('intensity'),
        )
        .order_by('-date')
    )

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


# ============================================================
# NEW ENDPOINTS (Chapter 1.7)
# ============================================================

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_calendar(request):
    """
    GET /api/moods/calendar/?month=6&year=2026
    Calendar view — moods organized by date for a given month.
    Returns each day with its mood entries.
    """
    now = timezone.localdate()
    month = int(request.query_params.get('month', now.month))
    year = int(request.query_params.get('year', now.year))

    entries = MoodEntry.objects.filter(
        user=request.user,
        created_at__month=month,
        created_at__year=year,
    ).order_by('created_at')

    # Group by date
    calendar_data = {}
    for entry in entries:
        date_str = entry.created_at.strftime('%Y-%m-%d')
        if date_str not in calendar_data:
            calendar_data[date_str] = {
                'date': date_str,
                'entries': [],
                'dominant_mood': None,
                'avg_intensity': 0,
                'count': 0,
            }
        calendar_data[date_str]['entries'].append({
            'id': entry.id,
            'mood': entry.mood,
            'mood_display': entry.get_mood_display(),
            'intensity': entry.intensity,
            'time': entry.created_at.strftime('%H:%M'),
        })
        calendar_data[date_str]['count'] += 1

    # Calculate dominant mood and avg intensity per day
    for date_str, day_data in calendar_data.items():
        moods = [e['mood'] for e in day_data['entries']]
        intensities = [e['intensity'] for e in day_data['entries']]
        mood_counter = Counter(moods)
        day_data['dominant_mood'] = mood_counter.most_common(1)[0][0]
        day_data['avg_intensity'] = round(sum(intensities) / len(intensities), 1)

    # Days with entries
    days_tracked = len(calendar_data)
    # Days in month
    import calendar
    days_in_month = calendar.monthrange(year, month)[1]

    return Response({
        'month': month,
        'year': year,
        'days_in_month': days_in_month,
        'days_tracked': days_tracked,
        'tracking_percentage': round((days_tracked / days_in_month) * 100, 1),
        'calendar': list(calendar_data.values()),
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_weekly_trends(request):
    """
    GET /api/moods/trends/weekly/?weeks=4
    Weekly mood trends — average intensity and dominant mood per week.
    Perfect for line charts.
    """
    weeks = int(request.query_params.get('weeks', 4))
    cutoff = timezone.now() - timedelta(weeks=weeks)

    entries = MoodEntry.objects.filter(
        user=request.user,
        created_at__gte=cutoff,
    )

    if not entries.exists():
        return Response({
            'weeks_requested': weeks,
            'data': [],
            'message': 'No mood data for this period.',
        })

    weekly = (
        entries.annotate(week=TruncWeek('created_at'))
        .values('week')
        .annotate(
            count=Count('id'),
            avg_intensity=Avg('intensity'),
        )
        .order_by('week')
    )

    # Add dominant mood per week
    weekly_data = []
    for week_info in weekly:
        week_start = week_info['week']
        week_end = week_start + timedelta(days=7)
        week_entries = entries.filter(
            created_at__gte=week_start,
            created_at__lt=week_end,
        )
        mood_counts = (
            week_entries.values('mood')
            .annotate(count=Count('mood'))
            .order_by('-count')
        )
        dominant = mood_counts[0]['mood'] if mood_counts else None

        weekly_data.append({
            'week_start': week_start.strftime('%Y-%m-%d'),
            'week_end': (week_end - timedelta(days=1)).strftime('%Y-%m-%d'),
            'entries_count': week_info['count'],
            'avg_intensity': round(week_info['avg_intensity'], 1),
            'dominant_mood': dominant,
        })

    return Response({
        'weeks_requested': weeks,
        'data': weekly_data,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_monthly_trends(request):
    """
    GET /api/moods/trends/monthly/?months=3
    Monthly mood trends — for long-term progress tracking.
    """
    months = int(request.query_params.get('months', 3))
    cutoff = timezone.now() - timedelta(days=months * 30)

    entries = MoodEntry.objects.filter(
        user=request.user,
        created_at__gte=cutoff,
    )

    if not entries.exists():
        return Response({
            'months_requested': months,
            'data': [],
            'message': 'No mood data for this period.',
        })

    monthly = (
        entries.annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(
            count=Count('id'),
            avg_intensity=Avg('intensity'),
        )
        .order_by('month')
    )

    monthly_data = []
    for month_info in monthly:
        month_start = month_info['month']
        month_entries = entries.filter(
            created_at__month=month_start.month,
            created_at__year=month_start.year,
        )
        mood_counts = (
            month_entries.values('mood')
            .annotate(count=Count('mood'))
            .order_by('-count')
        )
        dominant = mood_counts[0]['mood'] if mood_counts else None

        monthly_data.append({
            'month': month_start.strftime('%Y-%m'),
            'month_name': month_start.strftime('%B %Y'),
            'entries_count': month_info['count'],
            'avg_intensity': round(month_info['avg_intensity'], 1),
            'dominant_mood': dominant,
        })

    return Response({
        'months_requested': months,
        'data': monthly_data,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mood_patterns(request):
    """
    GET /api/moods/patterns/?days=30
    Mood pattern analysis — identifies trends and insights.
    Finds time-of-day patterns, trigger patterns, and mood shifts.
    """
    days = int(request.query_params.get('days', 30))
    cutoff = timezone.now() - timedelta(days=days)

    entries = MoodEntry.objects.filter(
        user=request.user,
        created_at__gte=cutoff,
    )

    total = entries.count()
    if total < 3:
        return Response({
            'period_days': days,
            'total_entries': total,
            'message': 'Need at least 3 mood entries to identify patterns. Keep checking in!',
        })

    # --- Time of Day Analysis ---
    hourly = (
        entries.annotate(hour=ExtractHour('created_at'))
        .values('hour')
        .annotate(
            count=Count('id'),
            avg_intensity=Avg('intensity'),
        )
        .order_by('hour')
    )

    time_of_day = {}
    for h in hourly:
        hour = h['hour']
        if 5 <= hour < 12:
            period = 'morning'
        elif 12 <= hour < 17:
            period = 'afternoon'
        elif 17 <= hour < 21:
            period = 'evening'
        else:
            period = 'night'

        if period not in time_of_day:
            time_of_day[period] = {'count': 0, 'total_intensity': 0}
        time_of_day[period]['count'] += h['count']
        time_of_day[period]['total_intensity'] += h['avg_intensity'] * h['count']

    for period, data in time_of_day.items():
        data['avg_intensity'] = round(data['total_intensity'] / data['count'], 1)
        del data['total_intensity']

    # --- Trigger Analysis ---
    all_triggers = []
    for entry in entries.exclude(triggers=''):
        triggers = [t.strip().lower() for t in entry.triggers.split(',') if t.strip()]
        all_triggers.extend(triggers)

    trigger_counts = Counter(all_triggers).most_common(10)

    # --- Positive vs Negative Mood Ratio ---
    positive_moods = ['happy', 'calm', 'grateful', 'hopeful']
    negative_moods = ['sad', 'anxious', 'angry', 'lonely', 'frustrated', 'overwhelmed']
    neutral_moods = ['neutral', 'tired']

    positive_count = entries.filter(mood__in=positive_moods).count()
    negative_count = entries.filter(mood__in=negative_moods).count()
    neutral_count = entries.filter(mood__in=neutral_moods).count()

    # --- Intensity Trend (is it getting better or worse?) ---
    first_half = entries.order_by('created_at')[:total // 2]
    second_half = entries.order_by('created_at')[total // 2:]

    first_avg = first_half.aggregate(avg=Avg('intensity'))['avg'] or 0
    second_avg = second_half.aggregate(avg=Avg('intensity'))['avg'] or 0

    if second_avg < first_avg - 0.3:
        intensity_trend = 'improving'
        trend_message = 'Your mood intensity has been decreasing. This could mean you are feeling calmer overall.'
    elif second_avg > first_avg + 0.3:
        intensity_trend = 'increasing'
        trend_message = 'Your mood intensity has been increasing. Consider talking to someone you trust.'
    else:
        intensity_trend = 'stable'
        trend_message = 'Your mood intensity has been stable. Consistency is a strength.'

    # --- Generate Insights ---
    insights = []

    if positive_count > negative_count:
        insights.append(
            f"You've logged more positive moods ({positive_count}) than difficult ones ({negative_count}). Keep nurturing what brings you joy."
        )
    elif negative_count > positive_count:
        insights.append(
            f"You've had {negative_count} difficult mood entries. Remember, it's okay to not be okay. Consider reaching out to someone you trust."
        )

    if trigger_counts:
        top_trigger = trigger_counts[0][0]
        insights.append(
            f"Your most common trigger is '{top_trigger}'. Awareness is the first step to managing it."
        )

    most_active_period = max(time_of_day.items(), key=lambda x: x[1]['count'])[0] if time_of_day else None
    if most_active_period:
        insights.append(
            f"You check in most during the {most_active_period}. This is your reflection time."
        )

    return Response({
        'period_days': days,
        'total_entries': total,
        'mood_balance': {
            'positive': positive_count,
            'negative': negative_count,
            'neutral': neutral_count,
        },
        'intensity_trend': {
            'direction': intensity_trend,
            'first_half_avg': round(first_avg, 1),
            'second_half_avg': round(second_avg, 1),
            'message': trend_message,
        },
        'time_of_day': time_of_day,
        'top_triggers': [
            {'trigger': t[0], 'count': t[1]} for t in trigger_counts
        ],
        'insights': insights,
    })