"""
SOLACE — Dashboard API
The Grand Finale — one endpoint to rule them all.
Everything the frontend needs on login, in a single response.
"""
import random
from apps.accounts.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Avg, Count, Sum
from datetime import timedelta


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    """
    GET /api/dashboard/
    The complete dashboard payload — called once on login.
    Returns greeting, mood status, journal stats, self-care,
    breathing, emergency contacts, and daily wellness bundle.

    This is what RadiantBear sees when they open Solace.
    """
    user = request.user
    now = timezone.now()
    today = timezone.localdate()

    # ----------------------------------------------------------
    # 1. TIME-AWARE GREETING
    # ----------------------------------------------------------
    from apps.wellness.models import WelcomeMessage

    hour = timezone.localtime().hour
    if 5 <= hour < 12:
        time_of_day = 'morning'
    elif 12 <= hour < 17:
        time_of_day = 'afternoon'
    elif 17 <= hour < 21:
        time_of_day = 'evening'
    else:
        time_of_day = 'night'

    greeting_qs = WelcomeMessage.objects.filter(
        category='greeting', is_active=True,
        time_of_day__in=[time_of_day, 'any'],
    )
    greeting = random.choice(list(greeting_qs)).message if greeting_qs.exists() else 'Welcome back!'

    affirmation_qs = WelcomeMessage.objects.filter(
        category='affirmation', is_active=True,
    )
    affirmation = random.choice(list(affirmation_qs)).message if affirmation_qs.exists() else 'You are enough.'

    # ----------------------------------------------------------
    # 2. USER PROFILE SNAPSHOT
    # ----------------------------------------------------------
    from apps.accounts.serializers import AVATAR_CHOICES

    avatar_emoji = '🙂'
    for av in AVATAR_CHOICES:
        if av['id'] == user.avatar:
            avatar_emoji = av['emoji']
            break

    profile = {
        'alias': user.alias,
        'avatar': user.avatar,
        'avatar_emoji': avatar_emoji,
        'user_type': user.get_user_type_display(),
        'status': user.status,
        'custom_status': user.custom_status,
        'theme': user.theme,
        'consent_given': user.consent_given,
    }

    # ----------------------------------------------------------
    # 3. MOOD STATUS
    # ----------------------------------------------------------
    from apps.moods.models import MoodEntry

    latest_mood = MoodEntry.objects.filter(user=user).first()
    today_moods = MoodEntry.objects.filter(user=user, created_at__date=today)
    has_checked_in_today = today_moods.exists()

    # 7-day mood summary
    week_ago = now - timedelta(days=7)
    week_moods = MoodEntry.objects.filter(user=user, created_at__gte=week_ago)
    week_avg = week_moods.aggregate(avg=Avg('intensity'))['avg']

    # Mood streak
    mood_streak = 0
    check_date = today
    while MoodEntry.objects.filter(user=user, created_at__date=check_date).exists():
        mood_streak += 1
        check_date -= timedelta(days=1)

    mood_data = {
        'has_checked_in_today': has_checked_in_today,
        'today_count': today_moods.count(),
        'latest': {
            'mood': latest_mood.mood if latest_mood else None,
            'mood_display': latest_mood.get_mood_display() if latest_mood else None,
            'intensity': latest_mood.intensity if latest_mood else None,
            'time_ago': _time_ago(latest_mood.created_at) if latest_mood else None,
        } if latest_mood else None,
        'week_average_intensity': round(week_avg, 1) if week_avg else None,
        'week_entries': week_moods.count(),
        'current_streak': mood_streak,
    }

    # ----------------------------------------------------------
    # 4. JOURNAL STATS
    # ----------------------------------------------------------
    from apps.journals.models import JournalEntry

    journal_entries = JournalEntry.objects.filter(user=user)
    journal_total = journal_entries.count()
    journal_stats = journal_entries.aggregate(
        total_words=Sum('word_count'),
    )
    latest_journal = journal_entries.first()

    journal_data = {
        'total_entries': journal_total,
        'total_words': journal_stats['total_words'] or 0,
        'favorites_count': journal_entries.filter(is_favorite=True).count(),
        'latest': {
            'title': latest_journal.title if latest_journal else None,
            'mood_tag': latest_journal.mood_tag if latest_journal else None,
            'time_ago': _time_ago(latest_journal.created_at) if latest_journal else None,
        } if latest_journal else None,
    }

    # ----------------------------------------------------------
    # 5. SELF-CARE TODAY
    # ----------------------------------------------------------
    from apps.wellness.models import SelfCareLog

    try:
        selfcare = SelfCareLog.objects.get(user=user, date=today)
        selfcare_data = {
            'has_logged_today': True,
            'completion_score': selfcare.completion_score,
            'max_score': 7,
            'checklist': {
                'ate_meals': selfcare.ate_meals,
                'took_vitamins': selfcare.took_vitamins,
                'hydrated': selfcare.hydrated,
                'enough_sleep': selfcare.enough_sleep,
                'exercised': selfcare.exercised,
                'went_outside': selfcare.went_outside,
                'connected_with_someone': selfcare.connected_with_someone,
            },
        }
    except SelfCareLog.DoesNotExist:
        selfcare_data = {
            'has_logged_today': False,
            'completion_score': 0,
            'max_score': 7,
            'message': 'How are you taking care of yourself today?',
        }

    # Self-care streak
    selfcare_streak = 0
    check_date = today
    while SelfCareLog.objects.filter(user=user, date=check_date).exists():
        selfcare_streak += 1
        check_date -= timedelta(days=1)

    selfcare_data['current_streak'] = selfcare_streak

    # ----------------------------------------------------------
    # 6. BREATHING STATS
    # ----------------------------------------------------------
    from apps.wellness.models import BreathingSession

    breathing_sessions = BreathingSession.objects.filter(user=user)
    breathing_total = breathing_sessions.count()
    breathing_stats = breathing_sessions.aggregate(
        total_seconds=Sum('duration_seconds'),
        total_cycles=Sum('cycles_completed'),
    )

    breathing_data = {
        'total_sessions': breathing_total,
        'total_minutes': round((breathing_stats['total_seconds'] or 0) / 60, 1),
        'total_cycles': breathing_stats['total_cycles'] or 0,
    }

    # ----------------------------------------------------------
    # 7. EMERGENCY CONTACTS SUMMARY
    # ----------------------------------------------------------
    from apps.emergency.models import PersonalEmergencyContact, CrisisHotline

    personal_contacts = PersonalEmergencyContact.objects.filter(user=user).count()
    primary_contact = PersonalEmergencyContact.objects.filter(
        user=user, is_primary=True
    ).first()
    hotlines_count = CrisisHotline.objects.filter(is_active=True).count()

    emergency_data = {
        'personal_contacts_count': personal_contacts,
        'primary_contact': {
            'name': primary_contact.name,
            'phone': primary_contact.phone,
        } if primary_contact else None,
        'hotlines_available': hotlines_count,
        'panic_button_url': '/api/emergency/panic/',
    }

    # ----------------------------------------------------------
    # 8. QUICK ACTIONS
    # ----------------------------------------------------------
    quick_actions = []

    if not has_checked_in_today:
        quick_actions.append({
            'action': 'mood_checkin',
            'label': 'How are you feeling today?',
            'emoji': '😊',
            'url': '/api/moods/checkin/',
        })

    if not selfcare_data['has_logged_today']:
        quick_actions.append({
            'action': 'selfcare',
            'label': 'Log your self-care today',
            'emoji': '✅',
            'url': '/api/wellness/selfcare/today/',
        })

    if journal_total == 0:
        quick_actions.append({
            'action': 'journal',
            'label': 'Write your first journal entry',
            'emoji': '📓',
            'url': '/api/journals/',
        })
    else:
        quick_actions.append({
            'action': 'journal',
            'label': 'Write in your journal',
            'emoji': '📓',
            'url': '/api/journals/',
        })

    quick_actions.append({
        'action': 'breathe',
        'label': 'Take a breathing exercise',
        'emoji': '🧘',
        'url': '/api/wellness/breathing/techniques/',
    })

    # ----------------------------------------------------------
    # 9. ASSEMBLE THE RESPONSE
    # ----------------------------------------------------------
    return Response({
        'greeting': greeting,
        'affirmation': affirmation,
        'time_of_day': time_of_day,
        'profile': profile,
        'mood': mood_data,
        'journal': journal_data,
        'selfcare': selfcare_data,
        'breathing': breathing_data,
        'emergency': emergency_data,
        'quick_actions': quick_actions,
        'message': 'If ever you need help, we are just right here.',
    })


def _time_ago(dt):
    """Human-readable time ago string."""
    diff = timezone.now() - dt
    if diff.days > 30:
        return f"{diff.days // 30}mo ago"
    if diff.days > 0:
        return f"{diff.days}d ago"
    hours = diff.seconds // 3600
    if hours > 0:
        return f"{hours}h ago"
    minutes = diff.seconds // 60
    if minutes > 0:
        return f"{minutes}m ago"
    return "just now"


# ----------------------------------------------------------
# ADMIN DASHBOARD
# ----------------------------------------------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_dashboard(request):
    """
    GET /api/admin/dashboard/
    Admin-only dashboard — system-wide stats.
    Only accessible by staff/superusers.
    """
    from apps.accounts.models import User
    from apps.moods.models import MoodEntry
    from apps.journals.models import JournalEntry
    from apps.wellness.models import SelfCareLog, BreathingSession

    user = request.user
    if not user.is_staff:
        return Response({'error': 'Admin access required.'}, status=403)

    now = timezone.now()
    today = timezone.localdate()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    # --- User Stats ---
    total_users = User.objects.filter(is_active=True).count()
    new_users_week = User.objects.filter(date_joined__gte=week_ago).count()
    new_users_month = User.objects.filter(date_joined__gte=month_ago).count()

    # Active today = users who logged a mood, journal, or selfcare today
    # ✅ NEW
    active_today = User.objects.filter(
        mood_entries__created_at__date=today
    ).distinct().count()

    # --- Mood Stats ---
    total_moods = MoodEntry.objects.count()
    moods_today = MoodEntry.objects.filter(created_at__date=today).count()
    moods_week = MoodEntry.objects.filter(created_at__gte=week_ago).count()

    # Top moods this week
    top_moods = (
        MoodEntry.objects.filter(created_at__gte=week_ago)
        .values('mood')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    # --- Journal Stats ---
    total_journals = JournalEntry.objects.count()
    journals_today = JournalEntry.objects.filter(created_at__date=today).count()
    journals_week = JournalEntry.objects.filter(created_at__gte=week_ago).count()
    total_words = JournalEntry.objects.aggregate(w=Sum('word_count'))['w'] or 0

    # --- Wellness Stats ---
    total_selfcare = SelfCareLog.objects.count()
    selfcare_today = SelfCareLog.objects.filter(date=today).count()
    avg_selfcare = SelfCareLog.objects.aggregate(avg=Avg('completion_score'))['avg']

    total_breathing = BreathingSession.objects.count()
    breathing_minutes = round(
        (BreathingSession.objects.aggregate(s=Sum('duration_seconds'))['s'] or 0) / 60, 1
    )

    # --- Recent Users ---
    recent_users = list(
        User.objects.filter(is_active=True)
        .order_by('-date_joined')[:10]
        .values('id', 'username', 'alias', 'user_type', 'date_joined', 'is_staff')
    )
    for u in recent_users:
        u['date_joined'] = u['date_joined'].isoformat()

    # --- User Type Distribution ---
    user_types = list(
        User.objects.filter(is_active=True)
        .values('user_type')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    return Response({
        'overview': {
            'total_users': total_users,
            'active_today': active_today,
            'new_users_week': new_users_week,
            'new_users_month': new_users_month,
            'total_moods': total_moods,
            'total_journals': total_journals,
            'total_words': total_words,
        },
        'mood_stats': {
            'today': moods_today,
            'this_week': moods_week,
            'top_moods': list(top_moods),
        },
        'journal_stats': {
            'today': journals_today,
            'this_week': journals_week,
        },
        'wellness_stats': {
            'selfcare_logs_today': selfcare_today,
            'selfcare_total': total_selfcare,
            'selfcare_avg_score': round(avg_selfcare, 1) if avg_selfcare else 0,
            'breathing_sessions': total_breathing,
            'breathing_minutes': breathing_minutes,
        },
        'recent_users': recent_users,
        'user_types': user_types,
        'generated_at': now.isoformat(),
    })