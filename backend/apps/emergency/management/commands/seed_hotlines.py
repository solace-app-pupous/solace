"""Seed Philippine crisis hotlines into the database."""
from django.core.management.base import BaseCommand
from apps.emergency.models import CrisisHotline


class Command(BaseCommand):
    help = 'Seeds Philippine crisis hotlines into the database'

    def handle(self, *args, **options):
        hotlines = [
            {
                'name': 'NCMH Crisis Hotline',
                'organization': 'National Center for Mental Health',
                'phone': '1553',
                'description': 'Free 24/7 crisis hotline for mental health emergencies.',
                'website': 'https://ncmh.gov.ph',
                'is_24_7': True,
                'display_order': 1,
            },
            {
                'name': 'HOPELINE',
                'organization': 'Natasha Goulbourn Foundation',
                'phone': '0917-558-4673 / 0918-873-4673',
                'description': 'Suicide prevention and emotional crisis support.',
                'website': 'https://ngf-hope.org',
                'is_24_7': True,
                'display_order': 2,
            },
            {
                'name': 'In Touch Community Services',
                'organization': 'In Touch Crisis Line',
                'phone': '0917-800-1123 / 0922-893-8944',
                'description': 'Crisis intervention and counseling.',
                'website': '',
                'is_24_7': False,
                'display_order': 3,
            },
            {
                'name': 'Tawag Paglaum',
                'organization': 'Center for Life Enrichment',
                'phone': '0917-898-8727',
                'description': 'Emotional and psychological support hotline.',
                'website': '',
                'is_24_7': False,
                'display_order': 4,
            },
            {
                'name': 'PUP Guidance & Counseling Office',
                'organization': 'Polytechnic University of the Philippines',
                'phone': '(02) 5335-1787',
                'description': 'PUP student counseling and guidance services.',
                'website': 'https://www.pup.edu.ph',
                'is_24_7': False,
                'display_order': 5,
            },
        ]

        created_count = 0
        for hotline_data in hotlines:
            _, created = CrisisHotline.objects.get_or_create(
                name=hotline_data['name'],
                defaults=hotline_data,
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {created_count} crisis hotlines!')
        )