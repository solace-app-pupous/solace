"""Seed breathing techniques into the database."""
from django.core.management.base import BaseCommand
from apps.wellness.models import BreathingTechnique


class Command(BaseCommand):
    help = 'Seeds breathing exercise techniques'

    def handle(self, *args, **options):
        techniques = [
            {
                'name': '4-7-8 Relaxing Breath',
                'description': 'The 4-7-8 technique is a natural tranquilizer for the nervous system. Developed by Dr. Andrew Weil, it helps reduce anxiety and promotes sleep. Breathe in for 4, hold for 7, exhale for 8.',
                'category': 'calming',
                'difficulty': 'beginner',
                'inhale_seconds': 4,
                'hold_seconds': 7,
                'exhale_seconds': 8,
                'hold_after_exhale': 0,
                'default_cycles': 4,
                'estimated_minutes': 1.3,
                'color_theme': '#1565C0',
                'emoji': '🌊',
                'tip': 'Place the tip of your tongue against the ridge behind your upper front teeth. Keep it there through the entire exercise.',
                'display_order': 1,
            },
            {
                'name': 'Box Breathing',
                'description': 'Used by Navy SEALs to stay calm under pressure. Equal parts inhale, hold, exhale, and hold. Excellent for focus and stress management.',
                'category': 'focus',
                'difficulty': 'beginner',
                'inhale_seconds': 4,
                'hold_seconds': 4,
                'exhale_seconds': 4,
                'hold_after_exhale': 4,
                'default_cycles': 4,
                'estimated_minutes': 1.1,
                'color_theme': '#2E7D32',
                'emoji': '📦',
                'tip': 'Imagine tracing the sides of a box as you breathe. Each side is one phase.',
                'display_order': 2,
            },
            {
                'name': 'Simple Calm Breath',
                'description': 'The simplest breathing exercise. Just breathe in slowly and breathe out slowly. Perfect for beginners or when you need a quick reset.',
                'category': 'calming',
                'difficulty': 'beginner',
                'inhale_seconds': 4,
                'hold_seconds': 0,
                'exhale_seconds': 6,
                'hold_after_exhale': 0,
                'default_cycles': 6,
                'estimated_minutes': 1.0,
                'color_theme': '#7B1FA2',
                'emoji': '🍃',
                'tip': 'Close your eyes. Focus only on the air entering and leaving your body.',
                'display_order': 3,
            },
            {
                'name': 'Energizing Breath',
                'description': 'A quick, energizing breath pattern. Short inhale and exhale with no holds. Helps wake you up and increase alertness.',
                'category': 'energizing',
                'difficulty': 'beginner',
                'inhale_seconds': 3,
                'hold_seconds': 0,
                'exhale_seconds': 3,
                'hold_after_exhale': 0,
                'default_cycles': 8,
                'estimated_minutes': 0.8,
                'color_theme': '#F57F17',
                'emoji': '☀️',
                'tip': 'Sit up straight. Breathe through your nose with a bit more force than usual.',
                'display_order': 4,
            },
            {
                'name': 'Sleep Breath',
                'description': 'A deeply relaxing pattern designed to prepare your body for sleep. Long exhales activate your parasympathetic nervous system.',
                'category': 'sleep',
                'difficulty': 'beginner',
                'inhale_seconds': 4,
                'hold_seconds': 7,
                'exhale_seconds': 8,
                'hold_after_exhale': 2,
                'default_cycles': 3,
                'estimated_minutes': 1.1,
                'color_theme': '#283593',
                'emoji': '🌙',
                'tip': 'Do this lying down in bed. Let your body sink into the mattress with each exhale.',
                'display_order': 5,
            },
            {
                'name': 'Anxiety Relief',
                'description': 'Extended exhale breathing calms the fight-or-flight response. The longer exhale signals your brain that you are safe.',
                'category': 'anxiety',
                'difficulty': 'beginner',
                'inhale_seconds': 4,
                'hold_seconds': 2,
                'exhale_seconds': 8,
                'hold_after_exhale': 0,
                'default_cycles': 5,
                'estimated_minutes': 1.2,
                'color_theme': '#00695C',
                'emoji': '🫧',
                'tip': 'Imagine blowing bubbles on the exhale — slow, steady, and gentle.',
                'display_order': 6,
            },
            {
                'name': '5-5-5 Triangle Breath',
                'description': 'A balanced three-phase breathing technique. Equal inhale, hold, and exhale. Great for centering yourself before a test or presentation.',
                'category': 'focus',
                'difficulty': 'intermediate',
                'inhale_seconds': 5,
                'hold_seconds': 5,
                'exhale_seconds': 5,
                'hold_after_exhale': 0,
                'default_cycles': 4,
                'estimated_minutes': 1.0,
                'color_theme': '#4E342E',
                'emoji': '🔺',
                'tip': 'Imagine a triangle. Each side represents one phase of the breath.',
                'display_order': 7,
            },
            {
                'name': 'Deep Belly Breath',
                'description': 'Diaphragmatic breathing that fills your belly, not just your chest. Reduces tension and lowers heart rate. The foundation of all breathing exercises.',
                'category': 'calming',
                'difficulty': 'beginner',
                'inhale_seconds': 5,
                'hold_seconds': 2,
                'exhale_seconds': 5,
                'hold_after_exhale': 0,
                'default_cycles': 5,
                'estimated_minutes': 1.0,
                'color_theme': '#388E3C',
                'emoji': '🫁',
                'tip': 'Place one hand on your chest and one on your belly. Only the belly hand should move.',
                'display_order': 8,
            },
        ]

        created_count = 0
        for tech_data in techniques:
            _, created = BreathingTechnique.objects.get_or_create(
                name=tech_data['name'],
                defaults=tech_data,
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {created_count} breathing techniques!')
        )