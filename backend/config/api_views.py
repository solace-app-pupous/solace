"""
SOLACE — API Root, Health Check, and Documentation
System status, version info, and endpoint directory
"""
import django
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from django.db import connection


@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    """
    GET /api/
    Welcome to the Solace API — endpoint directory.
    """
    base = request.build_absolute_uri('/api')

    return Response({
        'name': 'Solace API',
        'tagline': 'Mental Health Companion for PUP-OUS Students',
        'version': '1.0.0',
        'phase': 'Phase 1 — Core Backend',
        'documentation': {
            'health': f'{base}/health/',
            'version': f'{base}/version/',
            'endpoints': f'{base}/endpoints/',
        },
        'modules': {
            'auth': {
                'base': f'{base}/auth/',
                'endpoints': {
                    'register': f'{base}/auth/register/',
                    'login': f'{base}/auth/login/',
                    'token_refresh': f'{base}/auth/token/refresh/',
                    'profile': f'{base}/auth/profile/',
                    'profile_update': f'{base}/auth/profile/update/',
                    'change_password': f'{base}/auth/change-password/',
                    'notifications': f'{base}/auth/notifications/',
                    'avatars': f'{base}/auth/avatars/',
                    'statuses': f'{base}/auth/statuses/',
                    'themes': f'{base}/auth/themes/',
                    'privacy_dashboard': f'{base}/auth/privacy/',
                    'privacy_consent': f'{base}/auth/privacy/consent/',
                    'privacy_export': f'{base}/auth/privacy/export/',
                    'privacy_history': f'{base}/auth/privacy/history/',
                    'delete_all_data': f'{base}/auth/privacy/delete-all/',
                    'delete_account': f'{base}/auth/delete-account/',
                },
            },
            'moods': {
                'base': f'{base}/moods/',
                'endpoints': {
                    'checkin': f'{base}/moods/checkin/',
                    'today': f'{base}/moods/today/',
                    'latest': f'{base}/moods/latest/',
                    'history': f'{base}/moods/history/',
                    'summary': f'{base}/moods/summary/',
                    'calendar': f'{base}/moods/calendar/',
                    'weekly_trends': f'{base}/moods/trends/weekly/',
                    'monthly_trends': f'{base}/moods/trends/monthly/',
                    'patterns': f'{base}/moods/patterns/',
                },
            },
            'journals': {
                'base': f'{base}/journals/',
                'endpoints': {
                    'create': f'{base}/journals/',
                    'list': f'{base}/journals/list/',
                    'detail': f'{base}/journals/<id>/',
                    'update': f'{base}/journals/<id>/update/',
                    'delete': f'{base}/journals/<id>/delete/',
                    'favorites': f'{base}/journals/favorites/',
                    'toggle_favorite': f'{base}/journals/<id>/favorite/',
                    'stats': f'{base}/journals/stats/',
                },
            },
            'wellness': {
                'base': f'{base}/wellness/',
                'endpoints': {
                    'breathing_techniques': f'{base}/wellness/breathing/techniques/',
                    'breathing_technique_detail': f'{base}/wellness/breathing/techniques/<id>/',
                    'breathing_session_create': f'{base}/wellness/breathing/sessions/',
                    'breathing_session_history': f'{base}/wellness/breathing/sessions/history/',
                    'breathing_stats': f'{base}/wellness/breathing/stats/',
                    'selfcare_today': f'{base}/wellness/selfcare/today/',
                    'selfcare_history': f'{base}/wellness/selfcare/history/',
                    'selfcare_stats': f'{base}/wellness/selfcare/stats/',
                    'selfcare_weekly': f'{base}/wellness/selfcare/weekly/',
                    'greeting': f'{base}/wellness/greeting/',
                    'affirmation': f'{base}/wellness/affirmation/',
                    'quote': f'{base}/wellness/quote/',
                    'nudge': f'{base}/wellness/nudge/',
                    'encouragement': f'{base}/wellness/encouragement/',
                    'daily_bundle': f'{base}/wellness/daily-bundle/',
                },
            },
            'emergency': {
                'base': f'{base}/emergency/',
                'endpoints': {
                    'hotlines': f'{base}/emergency/hotlines/',
                    'contacts': f'{base}/emergency/contacts/',
                    'contact_detail': f'{base}/emergency/contacts/<id>/',
                    'panic_button': f'{base}/emergency/panic/',
                },
            },
            'moderation': {
                'base': f'{base}/moderation/',
                'endpoints': {
                    'check_text': f'{base}/moderation/check/',
                    'clean_text': f'{base}/moderation/clean/',
                    'stats': f'{base}/moderation/stats/',
                    'reload': f'{base}/moderation/reload/',
                },
            },
        },
        'message': 'If ever you need help, we are just right here.',
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    GET /api/health/
    System health check — database, Redis, services status.
    """
    health = {
        'status': 'healthy',
        'timestamp': timezone.now(),
        'checks': {},
    }

    # Check 1: Database
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        health['checks']['database'] = {
            'status': 'up',
            'engine': 'PostgreSQL',
        }
    except Exception as e:
        health['checks']['database'] = {
            'status': 'down',
            'error': str(e),
        }
        health['status'] = 'unhealthy'

    # Check 2: Redis
    try:
        import redis
        r = redis.Redis(host='127.0.0.1', port=6379, socket_timeout=2)
        r.ping()
        health['checks']['redis'] = {'status': 'up'}
    except Exception:
        health['checks']['redis'] = {'status': 'down'}
        # Redis down is degraded, not unhealthy
        if health['status'] == 'healthy':
            health['status'] = 'degraded'

    # Check 3: Data counts
    try:
        from apps.accounts.models import User
        from apps.moods.models import MoodEntry
        from apps.journals.models import JournalEntry
        from apps.wellness.models import BreathingTechnique, WelcomeMessage
        from apps.emergency.models import CrisisHotline
        from apps.moderation.models import FilteredWord

        health['checks']['data'] = {
            'status': 'up',
            'counts': {
                'users': User.objects.count(),
                'mood_entries': MoodEntry.objects.count(),
                'journal_entries': JournalEntry.objects.count(),
                'breathing_techniques': BreathingTechnique.objects.count(),
                'crisis_hotlines': CrisisHotline.objects.count(),
                'welcome_messages': WelcomeMessage.objects.count(),
                'filter_words': FilteredWord.objects.count(),
            },
        }
    except Exception as e:
        health['checks']['data'] = {
            'status': 'error',
            'error': str(e),
        }

    return Response(health)


@api_view(['GET'])
@permission_classes([AllowAny])
def version_info(request):
    """
    GET /api/version/
    API version and system information.
    """
    return Response({
        'app': 'Solace',
        'version': '1.0.0',
        'phase': 'Phase 1 — Core Backend',
        'django_version': django.get_version(),
        'python_version': __import__('sys').version.split()[0],
        'api_endpoints': 63,
        'modules': [
            {'name': 'Accounts & Anonymity', 'app': 'accounts', 'status': 'active'},
            {'name': 'Mood Tracking', 'app': 'moods', 'status': 'active'},
            {'name': 'Digital Journal', 'app': 'journals', 'status': 'active'},
            {'name': 'Wellness & Breathing', 'app': 'wellness', 'status': 'active'},
            {'name': 'Emergency & Safety', 'app': 'emergency', 'status': 'active'},
            {'name': 'Content Moderation', 'app': 'moderation', 'status': 'active'},
            {'name': 'AI Companion', 'app': 'ai_companion', 'status': 'planned'},
            {'name': 'Communities', 'app': 'communities', 'status': 'planned'},
        ],
        'seeded_data': {
            'crisis_hotlines': '5 Philippine hotlines',
            'breathing_techniques': '8 exercises',
            'welcome_messages': '47 greetings & affirmations',
            'filter_words': '44 words (EN/TL/BS)',
        },
        'target_audience': 'PUP-OUS Students & Working Students',
        'privacy': 'RA 10173 compliant',
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def endpoint_list(request):
    """
    GET /api/endpoints/
    Complete flat list of all API endpoints with methods and auth requirements.
    """
    endpoints = [
        # Auth
        {'method': 'POST', 'path': '/api/auth/register/', 'auth': False, 'description': 'Register new user (auto-alias)'},
        {'method': 'POST', 'path': '/api/auth/login/', 'auth': False, 'description': 'JWT login'},
        {'method': 'POST', 'path': '/api/auth/token/refresh/', 'auth': False, 'description': 'Refresh JWT token'},
        {'method': 'GET', 'path': '/api/auth/profile/', 'auth': True, 'description': 'Get my profile'},
        {'method': 'PATCH', 'path': '/api/auth/profile/update/', 'auth': True, 'description': 'Update profile settings'},
        {'method': 'POST', 'path': '/api/auth/change-password/', 'auth': True, 'description': 'Change password'},
        {'method': 'PATCH', 'path': '/api/auth/notifications/', 'auth': True, 'description': 'Update notification preferences'},
        {'method': 'GET', 'path': '/api/auth/avatars/', 'auth': False, 'description': 'List avatar choices'},
        {'method': 'GET', 'path': '/api/auth/statuses/', 'auth': False, 'description': 'List status choices'},
        {'method': 'GET', 'path': '/api/auth/themes/', 'auth': False, 'description': 'List theme choices'},
        {'method': 'GET', 'path': '/api/auth/privacy/', 'auth': True, 'description': 'Privacy dashboard'},
        {'method': 'PATCH', 'path': '/api/auth/privacy/consent/', 'auth': True, 'description': 'Update consent settings'},
        {'method': 'POST', 'path': '/api/auth/privacy/export/', 'auth': True, 'description': 'Export all my data'},
        {'method': 'GET', 'path': '/api/auth/privacy/history/', 'auth': True, 'description': 'Consent audit trail'},
        {'method': 'DELETE', 'path': '/api/auth/privacy/delete-all/', 'auth': True, 'description': 'Delete all data (keep account)'},
        {'method': 'PATCH', 'path': '/api/auth/consent/', 'auth': True, 'description': 'Quick consent update'},
        {'method': 'DELETE', 'path': '/api/auth/delete-account/', 'auth': True, 'description': 'Delete account permanently'},

        # Moods
        {'method': 'POST', 'path': '/api/moods/checkin/', 'auth': True, 'description': 'Log mood check-in'},
        {'method': 'GET', 'path': '/api/moods/today/', 'auth': True, 'description': 'Today\'s mood entries'},
        {'method': 'GET', 'path': '/api/moods/latest/', 'auth': True, 'description': 'Latest mood (dashboard)'},
        {'method': 'GET', 'path': '/api/moods/history/', 'auth': True, 'description': 'Mood history (paginated)'},
        {'method': 'GET', 'path': '/api/moods/summary/', 'auth': True, 'description': 'Mood summary & streaks'},
        {'method': 'GET', 'path': '/api/moods/calendar/', 'auth': True, 'description': 'Monthly mood calendar'},
        {'method': 'GET', 'path': '/api/moods/trends/weekly/', 'auth': True, 'description': 'Weekly mood trends'},
        {'method': 'GET', 'path': '/api/moods/trends/monthly/', 'auth': True, 'description': 'Monthly mood trends'},
        {'method': 'GET', 'path': '/api/moods/patterns/', 'auth': True, 'description': 'Mood pattern analysis'},

        # Journals
        {'method': 'POST', 'path': '/api/journals/', 'auth': True, 'description': 'Create journal entry'},
        {'method': 'GET', 'path': '/api/journals/list/', 'auth': True, 'description': 'List journals (search & filter)'},
        {'method': 'GET', 'path': '/api/journals/<id>/', 'auth': True, 'description': 'Read journal entry'},
        {'method': 'PATCH', 'path': '/api/journals/<id>/update/', 'auth': True, 'description': 'Update journal entry'},
        {'method': 'DELETE', 'path': '/api/journals/<id>/delete/', 'auth': True, 'description': 'Delete journal entry'},
        {'method': 'GET', 'path': '/api/journals/favorites/', 'auth': True, 'description': 'List favorite journals'},
        {'method': 'PATCH', 'path': '/api/journals/<id>/favorite/', 'auth': True, 'description': 'Toggle favorite'},
        {'method': 'GET', 'path': '/api/journals/stats/', 'auth': True, 'description': 'Journal statistics'},

        # Wellness — Breathing
        {'method': 'GET', 'path': '/api/wellness/breathing/techniques/', 'auth': False, 'description': 'List breathing techniques'},
        {'method': 'GET', 'path': '/api/wellness/breathing/techniques/<id>/', 'auth': False, 'description': 'Technique detail'},
        {'method': 'POST', 'path': '/api/wellness/breathing/sessions/', 'auth': True, 'description': 'Log breathing session'},
        {'method': 'GET', 'path': '/api/wellness/breathing/sessions/history/', 'auth': True, 'description': 'Breathing session history'},
        {'method': 'GET', 'path': '/api/wellness/breathing/stats/', 'auth': True, 'description': 'Breathing statistics'},

        # Wellness — Self-Care
        {'method': 'GET/POST/PATCH', 'path': '/api/wellness/selfcare/today/', 'auth': True, 'description': 'Today\'s self-care checklist'},
        {'method': 'GET', 'path': '/api/wellness/selfcare/history/', 'auth': True, 'description': 'Self-care history'},
        {'method': 'GET', 'path': '/api/wellness/selfcare/stats/', 'auth': True, 'description': 'Self-care statistics'},
        {'method': 'GET', 'path': '/api/wellness/selfcare/weekly/', 'auth': True, 'description': 'Weekly self-care view'},

        # Wellness — Greetings
        {'method': 'GET', 'path': '/api/wellness/greeting/', 'auth': False, 'description': 'Time-aware greeting'},
        {'method': 'GET', 'path': '/api/wellness/affirmation/', 'auth': False, 'description': 'Daily affirmation'},
        {'method': 'GET', 'path': '/api/wellness/quote/', 'auth': False, 'description': 'Motivational quote'},
        {'method': 'GET', 'path': '/api/wellness/nudge/', 'auth': False, 'description': 'Gentle wellness nudge'},
        {'method': 'GET', 'path': '/api/wellness/encouragement/', 'auth': False, 'description': 'Mood encouragement'},
        {'method': 'GET', 'path': '/api/wellness/daily-bundle/', 'auth': True, 'description': 'Complete daily wellness bundle'},

        # Emergency
        {'method': 'GET', 'path': '/api/emergency/hotlines/', 'auth': False, 'description': 'Crisis hotlines (PH)'},
        {'method': 'GET/POST', 'path': '/api/emergency/contacts/', 'auth': True, 'description': 'Emergency contacts'},
        {'method': 'GET/PATCH/DELETE', 'path': '/api/emergency/contacts/<id>/', 'auth': True, 'description': 'Contact detail'},
        {'method': 'GET', 'path': '/api/emergency/panic/', 'auth': False, 'description': 'PANIC BUTTON'},

        # Moderation
        {'method': 'POST', 'path': '/api/moderation/check/', 'auth': True, 'description': 'Check text for profanity'},
        {'method': 'POST', 'path': '/api/moderation/clean/', 'auth': True, 'description': 'Auto-censor text'},
        {'method': 'GET', 'path': '/api/moderation/stats/', 'auth': True, 'description': 'Moderation statistics'},
        {'method': 'POST', 'path': '/api/moderation/reload/', 'auth': True, 'description': 'Reload filter cache'},

        # System
        {'method': 'GET', 'path': '/api/', 'auth': False, 'description': 'API root & directory'},
        {'method': 'GET', 'path': '/api/health/', 'auth': False, 'description': 'System health check'},
        {'method': 'GET', 'path': '/api/version/', 'auth': False, 'description': 'Version & system info'},
        {'method': 'GET', 'path': '/api/endpoints/', 'auth': False, 'description': 'This endpoint list'},
    ]

    public = [e for e in endpoints if not e['auth']]
    protected = [e for e in endpoints if e['auth']]

    return Response({
        'total_endpoints': len(endpoints),
        'public_endpoints': len(public),
        'protected_endpoints': len(protected),
        'endpoints': endpoints,
    })
    
    

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    """
    GET /api/dashboard/
    The Grand Dashboard — everything a student needs on login.
    One endpoint. One call. Complete Solace experience.
    """
    import random
    from apps.moods.models import MoodEntry
    from apps.journals.models import JournalEntry
    from apps.wellness.models import BreathingSession, SelfCareLog, WelcomeMessage
    from apps.emergency.models import PersonalEmergencyContact
    from apps.accounts.models import User
    from datetime import timedelta

    user = request.user
    today = timezone.localdate()
    now = timezone.now()

    # ============================================================
    # 1. GREETING — Time-aware, mood-aware welcome
    # ============================================================
    hour = timezone.localtime().hour
    if 5 <= hour < 12:
        time_of_day = 'morning'
    elif 12 <= hour < 17:
        time_of_day = 'afternoon'
    elif 17 <= hour < 21:
        time_of_day = 'evening'
    else:
        time_of_day = 'night'

    # Get mood context
    latest_mood = MoodEntry.objects.filter(user=user).first()
    positive_moods = ['happy', 'calm', 'grateful', 'hopeful']
    negative_moods = ['sad', 'anxious', 'angry', 'lonely', 'frustrated', 'overwhelmed']

    if latest_mood and latest_mood.mood in positive_moods:
        mood_context = 'positive'
    elif latest_mood and latest_mood.mood in negative_moods:
        mood_context = 'negative'
    else:
        mood_context = 'any'

    # Pick greeting
    greetings = WelcomeMessage.objects.filter(
        category='greeting', is_active=True,
        time_of_day__in=[time_of_day, 'any'],
        mood_context__in=[mood_context, 'any'],
    )
    greeting = random.choice(list(greetings)).message if greetings.exists() else 'Welcome back!'

    # Pick affirmation
    affirmations = WelcomeMessage.objects.filter(
        category='affirmation', is_active=True,
        mood_context__in=[mood_context, 'any'],
    )
    affirmation = random.choice(list(affirmations)).message if affirmations.exists() else 'You are enough.'

    # Pick quote
    quotes = WelcomeMessage.objects.filter(
        category='quote', is_active=True,
        mood_context__in=[mood_context, 'any'],
    )
    quote_obj = random.choice(list(quotes)) if quotes.exists() else None

    # ============================================================
    # 2. USER PROFILE CARD
    # ============================================================
    from apps.accounts.serializers import AVATAR_CHOICES
    avatar_emoji = '🙂'
    for a in AVATAR_CHOICES:
        if a['id'] == user.avatar:
            avatar_emoji = a['emoji']
            break

    profile_card = {
        'alias': user.alias,
        'avatar': user.avatar,
        'avatar_emoji': avatar_emoji,
        'user_type': user.get_user_type_display(),
        'status': user.get_status_display(),
        'custom_status': user.custom_status,
        'theme': user.theme,
        'member_since': user.created_at,
    }

    # ============================================================
    # 3. MOOD STATUS — Latest mood + today's check-ins
    # ============================================================
    today_moods = MoodEntry.objects.filter(user=user, created_at__date=today)
    mood_status = {
        'has_checked_in_today': today_moods.exists(),
        'today_count': today_moods.count(),
        'latest': None,
    }
    if latest_mood:
        mood_status['latest'] = {
            'mood': latest_mood.mood,
            'mood_display': latest_mood.get_mood_display(),
            'intensity': latest_mood.intensity,
            'time_ago': _time_ago(latest_mood.created_at),
        }

    # Mood streak
    mood_streak = 0
    check_date = today
    while MoodEntry.objects.filter(user=user, created_at__date=check_date).exists():
        mood_streak += 1
        check_date -= timedelta(days=1)

    mood_status['streak'] = mood_streak

    # ============================================================
    # 4. JOURNAL STATUS — Recent entries + stats
    # ============================================================
    journal_count = JournalEntry.objects.filter(user=user).count()
    latest_journal = JournalEntry.objects.filter(user=user).first()

    journal_status = {
        'total_entries': journal_count,
        'latest': None,
    }
    if latest_journal:
        journal_status['latest'] = {
            'title': latest_journal.title,
            'mood_tag': latest_journal.mood_tag,
            'word_count': latest_journal.word_count,
            'time_ago': _time_ago(latest_journal.created_at),
        }

    # ============================================================
    # 5. SELF-CARE — Today's checklist status
    # ============================================================
    try:
        today_selfcare = SelfCareLog.objects.get(user=user, date=today)
        selfcare_status = {
            'has_logged_today': True,
            'score': today_selfcare.completion_score,
            'max_score': 7,
            'items_done': [
                item for item, done in [
                    ('🍽️ Ate meals', today_selfcare.ate_meals),
                    ('💊 Vitamins', today_selfcare.took_vitamins),
                    ('💧 Hydrated', today_selfcare.hydrated),
                    ('😴 Sleep', today_selfcare.enough_sleep),
                    ('🏃 Exercise', today_selfcare.exercised),
                    ('🌤️ Outside', today_selfcare.went_outside),
                    ('💬 Connected', today_selfcare.connected_with_someone),
                ] if done
            ],
        }
    except SelfCareLog.DoesNotExist:
        selfcare_status = {
            'has_logged_today': False,
            'score': 0,
            'max_score': 7,
            'message': 'How are you taking care of yourself today?',
        }

    # Self-care streak
    sc_streak = 0
    sc_date = today
    while SelfCareLog.objects.filter(user=user, date=sc_date).exists():
        sc_streak += 1
        sc_date -= timedelta(days=1)
    selfcare_status['streak'] = sc_streak

    # ============================================================
    # 6. BREATHING — Recent activity
    # ============================================================
    total_sessions = BreathingSession.objects.filter(user=user).count()
    latest_session = BreathingSession.objects.filter(user=user).first()

    breathing_status = {
        'total_sessions': total_sessions,
        'latest': None,
    }
    if latest_session:
        breathing_status['latest'] = {
            'technique': latest_session.technique.name if latest_session.technique else 'Free',
            'emoji': latest_session.technique.emoji if latest_session.technique else '🧘',
            'duration': latest_session.duration_display,
            'time_ago': _time_ago(latest_session.completed_at),
        }

    # ============================================================
    # 7. EMERGENCY — Contact count + primary
    # ============================================================
    contacts = PersonalEmergencyContact.objects.filter(user=user)
    primary = contacts.filter(is_primary=True).first()

    emergency_status = {
        'total_contacts': contacts.count(),
        'has_primary': primary is not None,
        'primary_name': primary.name if primary else None,
    }

    # ============================================================
    # 8. QUICK STATS — Numbers that matter
    # ============================================================
    week_ago = now - timedelta(days=7)
    quick_stats = {
        'moods_this_week': MoodEntry.objects.filter(user=user, created_at__gte=week_ago).count(),
        'journals_this_week': JournalEntry.objects.filter(user=user, created_at__gte=week_ago).count(),
        'breathing_this_week': BreathingSession.objects.filter(user=user, completed_at__gte=week_ago).count(),
        'total_journal_words': sum(
            JournalEntry.objects.filter(user=user).values_list('word_count', flat=True)
        ),
    }

    # ============================================================
    # 9. NUDGE — Gentle contextual suggestion
    # ============================================================
    nudge = None
    if not mood_status['has_checked_in_today']:
        nudge = 'You have not checked in today. How are you feeling?'
    elif not selfcare_status['has_logged_today']:
        nudge = 'You have not logged your self-care today. Take a moment?'
    elif journal_count == 0:
        nudge = 'You have not written in your journal yet. Your thoughts are safe here.'
    elif total_sessions == 0:
        nudge = 'Have you tried a breathing exercise? It only takes a minute.'
    else:
        nudges = WelcomeMessage.objects.filter(
            category='nudge', is_active=True,
            time_of_day__in=[time_of_day, 'any'],
        )
        nudge = random.choice(list(nudges)).message if nudges.exists() else 'Take a moment to breathe.'

    # ============================================================
    # BUILD RESPONSE
    # ============================================================
    return Response({
        'welcome': {
            'greeting': greeting,
            'affirmation': affirmation,
            'quote': {
                'text': quote_obj.message if quote_obj else 'Be kind to yourself.',
                'author': quote_obj.author if quote_obj and quote_obj.author else 'Unknown',
            },
            'nudge': nudge,
            'time_of_day': time_of_day,
        },
        'profile': profile_card,
        'mood': mood_status,
        'journal': journal_status,
        'selfcare': selfcare_status,
        'breathing': breathing_status,
        'emergency': emergency_status,
        'quick_stats': quick_stats,
        'timestamp': now,
    })


def _time_ago(dt):
    """Human-readable time ago helper."""
    diff = timezone.now() - dt
    if diff.days > 30:
        months = diff.days // 30
        return f"{months}mo ago"
    if diff.days > 0:
        return f"{diff.days}d ago"
    hours = diff.seconds // 3600
    if hours > 0:
        return f"{hours}h ago"
    minutes = diff.seconds // 60
    if minutes > 0:
        return f"{minutes}m ago"
    return "just now"