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


from .models import BreathingTechnique, BreathingSession, WelcomeMessage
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
    
# ============================================================
# COURTESY GREETINGS & REMINDERS (Chapter 1.10)
# ============================================================

def _get_time_of_day():
    """Determine current time of day in Manila timezone."""
    now = timezone.localtime()
    hour = now.hour
    if 5 <= hour < 12:
        return 'morning'
    elif 12 <= hour < 17:
        return 'afternoon'
    elif 17 <= hour < 21:
        return 'evening'
    else:
        return 'night'


def _get_mood_context(user):
    """Determine mood context from user's latest mood entry."""
    from apps.moods.models import MoodEntry
    latest = MoodEntry.objects.filter(user=user).first()
    if not latest:
        return 'any'

    positive_moods = ['happy', 'calm', 'grateful', 'hopeful']
    negative_moods = ['sad', 'anxious', 'angry', 'lonely', 'frustrated', 'overwhelmed']

    if latest.mood in positive_moods:
        return 'positive'
    elif latest.mood in negative_moods:
        return 'negative'
    return 'neutral'

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def welcome_greeting(request):
    """
    GET /api/wellness/greeting/
    Returns a context-aware greeting based on time of day and mood.
    If authenticated, personalizes with alias and mood context.
    """
    import random

    time_of_day = _get_time_of_day()
    mood_context = 'any'
    alias = None

    if request.user.is_authenticated:
        alias = request.user.alias
        mood_context = _get_mood_context(request.user)

    # Get time-specific greeting
    greetings = WelcomeMessage.objects.filter(
        category='greeting',
        is_active=True,
    ).filter(
        time_of_day__in=[time_of_day, 'any'],
    )

    # Prefer mood-matched if available
    mood_matched = greetings.filter(mood_context__in=[mood_context, 'any'])
    greeting_pool = mood_matched if mood_matched.exists() else greetings

    greeting = None
    if greeting_pool.exists():
        greeting = random.choice(list(greeting_pool))

    # Build response
    response_data = {
        'time_of_day': time_of_day,
        'greeting': greeting.message if greeting else f'Welcome to Solace!',
    }

    if alias:
        response_data['alias'] = alias
        response_data['mood_context'] = mood_context

    return Response(response_data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def daily_affirmation(request):
    """
    GET /api/wellness/affirmation/
    Returns a random daily affirmation.
    Mood-aware if user is authenticated.
    """
    import random

    mood_context = 'any'
    if request.user.is_authenticated:
        mood_context = _get_mood_context(request.user)

    affirmations = WelcomeMessage.objects.filter(
        category='affirmation',
        is_active=True,
        mood_context__in=[mood_context, 'any'],
    )

    if not affirmations.exists():
        affirmations = WelcomeMessage.objects.filter(
            category='affirmation', is_active=True,
        )

    affirmation = random.choice(list(affirmations)) if affirmations.exists() else None

    return Response({
        'affirmation': affirmation.message if affirmation else 'You are enough.',
        'mood_context': mood_context,
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def motivational_quote(request):
    """
    GET /api/wellness/quote/
    Returns a random motivational quote with attribution.
    """
    import random

    mood_context = 'any'
    if request.user.is_authenticated:
        mood_context = _get_mood_context(request.user)

    quotes = WelcomeMessage.objects.filter(
        category='quote',
        is_active=True,
        mood_context__in=[mood_context, 'any'],
    )

    if not quotes.exists():
        quotes = WelcomeMessage.objects.filter(
            category='quote', is_active=True,
        )

    quote = random.choice(list(quotes)) if quotes.exists() else None

    return Response({
        'quote': quote.message if quote else 'Be gentle with yourself.',
        'author': quote.author if quote and quote.author else 'Unknown',
        'mood_context': mood_context,
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def gentle_nudge(request):
    """
    GET /api/wellness/nudge/
    Returns a gentle wellness nudge/reminder.
    Time-aware and mood-aware.
    """
    import random

    time_of_day = _get_time_of_day()
    mood_context = 'any'
    if request.user.is_authenticated:
        mood_context = _get_mood_context(request.user)

    nudges = WelcomeMessage.objects.filter(
        category='nudge',
        is_active=True,
        time_of_day__in=[time_of_day, 'any'],
        mood_context__in=[mood_context, 'any'],
    )

    if not nudges.exists():
        nudges = WelcomeMessage.objects.filter(
            category='nudge', is_active=True,
        )

    nudge = random.choice(list(nudges)) if nudges.exists() else None

    return Response({
        'nudge': nudge.message if nudge else 'Take a moment to breathe.',
        'time_of_day': time_of_day,
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def encouragement(request):
    """
    GET /api/wellness/encouragement/
    Returns mood-specific encouragement.
    """
    import random

    mood_context = 'any'
    if request.user.is_authenticated:
        mood_context = _get_mood_context(request.user)

    messages = WelcomeMessage.objects.filter(
        category='encouragement',
        is_active=True,
        mood_context__in=[mood_context, 'any'],
    )

    if not messages.exists():
        messages = WelcomeMessage.objects.filter(
            category='encouragement', is_active=True,
        )

    msg = random.choice(list(messages)) if messages.exists() else None

    return Response({
        'encouragement': msg.message if msg else 'You are doing great.',
        'mood_context': mood_context,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def daily_bundle(request):
    """
    GET /api/wellness/daily-bundle/
    Returns a complete daily wellness bundle:
    greeting + affirmation + quote + nudge + encouragement
    Perfect for the dashboard on login.
    """
    import random

    time_of_day = _get_time_of_day()
    mood_context = _get_mood_context(request.user)

    def pick_random(category, time_filter=False):
        qs = WelcomeMessage.objects.filter(
            category=category,
            is_active=True,
            mood_context__in=[mood_context, 'any'],
        )
        if time_filter:
            qs = qs.filter(time_of_day__in=[time_of_day, 'any'])
        if not qs.exists():
            qs = WelcomeMessage.objects.filter(
                category=category, is_active=True,
            )
        return random.choice(list(qs)) if qs.exists() else None

    greeting = pick_random('greeting', time_filter=True)
    affirmation = pick_random('affirmation')
    quote = pick_random('quote')
    nudge = pick_random('nudge', time_filter=True)
    enc = pick_random('encouragement')

    return Response({
        'alias': request.user.alias,
        'time_of_day': time_of_day,
        'mood_context': mood_context,
        'greeting': greeting.message if greeting else 'Welcome back!',
        'affirmation': affirmation.message if affirmation else 'You are enough.',
        'quote': {
            'text': quote.message if quote else 'Be kind to yourself.',
            'author': quote.author if quote and quote.author else 'Unknown',
        },
        'nudge': nudge.message if nudge else 'Take a deep breath.',
        'encouragement': enc.message if enc else 'You are doing great.',
    })
    """Determine current time of day in Manila timezone."""
    now = timezone.localtime()
    hour = now.hour
    if 5 <= hour < 12:
        return 'morning'
    elif 12 <= hour < 17:
        return 'afternoon'
    elif 17 <= hour < 21:
        return 'evening'
    else:
        return 'night'


def _get_mood_context(user):
    """Determine mood context from user's latest mood entry."""
    from apps.moods.models import MoodEntry
    latest = MoodEntry.objects.filter(user=user).first()
    if not latest:
        return 'any'

    positive_moods = ['happy', 'calm', 'grateful', 'hopeful']
    negative_moods = ['sad', 'anxious', 'angry', 'lonely', 'frustrated', 'overwhelmed']

