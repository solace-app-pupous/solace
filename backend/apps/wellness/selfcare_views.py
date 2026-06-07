"""
SOLACE — Self-Care Tracker Views
Daily checklist, history, streaks, and stats
"""
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Avg, Sum, Count
from datetime import timedelta

from .models import SelfCareLog
from .selfcare_serializers import SelfCareCreateSerializer, SelfCareLogSerializer


@api_view(['GET', 'POST', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def today_selfcare(request):
    """
    GET   /api/wellness/selfcare/today/ — Get today's checklist
    POST  /api/wellness/selfcare/today/ — Create today's checklist
    PATCH /api/wellness/selfcare/today/ — Update today's checklist
    """
    today = timezone.localdate()
    user = request.user

    if request.method == 'GET':
        try:
            log = SelfCareLog.objects.get(user=user, date=today)
            serializer = SelfCareLogSerializer(log)
            return Response(serializer.data)
        except SelfCareLog.DoesNotExist:
            return Response({
                'message': 'You have not checked in today yet. How are you taking care of yourself?',
                'date': today,
                'has_logged': False,
                'checklist': [
                    {'item': 'Ate meals', 'done': False, 'emoji': '🍽️'},
                    {'item': 'Took vitamins/meds', 'done': False, 'emoji': '💊'},
                    {'item': 'Drank enough water', 'done': False, 'emoji': '💧'},
                    {'item': 'Got enough sleep', 'done': False, 'emoji': '😴'},
                    {'item': 'Moved/exercised', 'done': False, 'emoji': '🏃'},
                    {'item': 'Went outside', 'done': False, 'emoji': '🌤️'},
                    {'item': 'Connected with someone', 'done': False, 'emoji': '💬'},
                ],
            })

    elif request.method == 'POST':
        # Check if already exists
        if SelfCareLog.objects.filter(user=user, date=today).exists():
            return Response(
                {'error': 'You already have a log for today. Use PATCH to update.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = SelfCareCreateSerializer(
            data=request.data,
            context={'request': request, 'date': today},
        )
        serializer.is_valid(raise_exception=True)
        log = serializer.save()
        output = SelfCareLogSerializer(log)
        return Response({
            'message': f"Self-care logged! You completed {log.completion_score}/7 items today.",
            'log': output.data,
        }, status=status.HTTP_201_CREATED)

    elif request.method == 'PATCH':
        try:
            log = SelfCareLog.objects.get(user=user, date=today)
        except SelfCareLog.DoesNotExist:
            return Response(
                {'error': 'No log for today yet. Use POST to create one first.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = SelfCareCreateSerializer(
            log, data=request.data, partial=True,
            context={'request': request, 'date': today},
        )
        serializer.is_valid(raise_exception=True)
        log = serializer.save()
        output = SelfCareLogSerializer(log)
        return Response({
            'message': f"Updated! You've completed {log.completion_score}/7 items today.",
            'log': output.data,
        })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def selfcare_history(request):
    """
    GET /api/wellness/selfcare/history/?days=14
    Self-care history for the specified period.
    """
    days = int(request.query_params.get('days', 14))
    cutoff = timezone.localdate() - timedelta(days=days)

    logs = SelfCareLog.objects.filter(
        user=request.user,
        date__gte=cutoff,
    ).order_by('-date')

    serializer = SelfCareLogSerializer(logs, many=True)
    return Response({
        'period_days': days,
        'total_logs': logs.count(),
        'logs': serializer.data,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def selfcare_stats(request):
    """
    GET /api/wellness/selfcare/stats/?days=30
    Self-care statistics and streaks.
    """
    days = int(request.query_params.get('days', 30))
    cutoff = timezone.localdate() - timedelta(days=days)

    logs = SelfCareLog.objects.filter(
        user=request.user,
        date__gte=cutoff,
    )

    total = logs.count()
    if total == 0:
        return Response({
            'period_days': days,
            'total_logs': 0,
            'message': 'No self-care logs yet. Start by checking in today!',
        })

    stats = logs.aggregate(
        avg_score=Avg('completion_score'),
        total_score=Sum('completion_score'),
    )

    # Item-by-item completion rates
    item_stats = {
        'ate_meals': logs.filter(ate_meals=True).count(),
        'took_vitamins': logs.filter(took_vitamins=True).count(),
        'hydrated': logs.filter(hydrated=True).count(),
        'enough_sleep': logs.filter(enough_sleep=True).count(),
        'exercised': logs.filter(exercised=True).count(),
        'went_outside': logs.filter(went_outside=True).count(),
        'connected_with_someone': logs.filter(connected_with_someone=True).count(),
    }

    item_rates = {
        item: {
            'completed': count,
            'rate': f"{round((count / total) * 100)}%",
        }
        for item, count in item_stats.items()
    }

    # Find strongest and weakest habits
    sorted_items = sorted(item_stats.items(), key=lambda x: x[1], reverse=True)
    strongest = sorted_items[0][0].replace('_', ' ').title()
    weakest = sorted_items[-1][0].replace('_', ' ').title()

    # Perfect days (7/7)
    perfect_days = logs.filter(completion_score=7).count()

    # Streak calculation
    streak = 0
    check_date = timezone.localdate()
    while True:
        has_log = logs.filter(date=check_date).exists()
        if has_log:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    # Insights
    avg = stats['avg_score'] or 0
    insights = []

    if avg >= 5:
        insights.append("You're consistently taking great care of yourself! Keep it up! 🌟")
    elif avg >= 3:
        insights.append("You're making good progress. Small habits add up over time. 🌱")
    else:
        insights.append("Remember, any self-care is better than none. Be gentle with yourself. 💛")

    if weakest:
        insights.append(f"Your area for growth is '{weakest}'. Could you try it tomorrow?")

    if perfect_days > 0:
        insights.append(f"You've had {perfect_days} perfect day(s)! Amazing! 🏆")

    if streak > 1:
        insights.append(f"You're on a {streak}-day self-care streak! Don't break the chain! 🔥")

    return Response({
        'period_days': days,
        'total_logs': total,
        'average_score': round(avg, 1),
        'perfect_days': perfect_days,
        'current_streak': streak,
        'strongest_habit': strongest,
        'weakest_habit': weakest,
        'item_completion_rates': item_rates,
        'insights': insights,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def selfcare_weekly(request):
    """
    GET /api/wellness/selfcare/weekly/
    Weekly self-care summary — perfect for the Progress screen.
    """
    today = timezone.localdate()
    start_of_week = today - timedelta(days=today.weekday())

    logs = SelfCareLog.objects.filter(
        user=request.user,
        date__gte=start_of_week,
        date__lte=today,
    ).order_by('date')

    days_data = []
    for i in range(7):
        day = start_of_week + timedelta(days=i)
        day_name = day.strftime('%A')
        log = logs.filter(date=day).first()

        if day > today:
            days_data.append({
                'date': day,
                'day': day_name,
                'status': 'future',
                'score': None,
            })
        elif log:
            days_data.append({
                'date': day,
                'day': day_name,
                'status': 'completed',
                'score': log.completion_score,
            })
        else:
            days_data.append({
                'date': day,
                'day': day_name,
                'status': 'missed',
                'score': 0,
            })

    completed_days = sum(1 for d in days_data if d['status'] == 'completed')
    total_score = sum(d['score'] or 0 for d in days_data)

    return Response({
        'week_start': start_of_week,
        'week_end': start_of_week + timedelta(days=6),
        'days_completed': completed_days,
        'total_score': total_score,
        'max_possible': completed_days * 7 if completed_days > 0 else 7,
        'days': days_data,
    })