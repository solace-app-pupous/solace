"""Seed courtesy greetings, affirmations, quotes, and nudges."""
from django.core.management.base import BaseCommand
from apps.wellness.models import WelcomeMessage


class Command(BaseCommand):
    help = 'Seeds welcome messages, affirmations, and quotes'

    def handle(self, *args, **options):
        messages = [
            # === GREETINGS (Time-aware) ===
            {'message': 'Good morning! A new day, a fresh start. You got this.', 'category': 'greeting', 'time_of_day': 'morning', 'mood_context': 'any'},
            {'message': 'Rise and shine! Today is full of possibilities.', 'category': 'greeting', 'time_of_day': 'morning', 'mood_context': 'any'},
            {'message': 'Magandang umaga! Simula na naman ng bagong araw.', 'category': 'greeting', 'time_of_day': 'morning', 'mood_context': 'any'},
            {'message': 'Good morning. Remember, even small steps count.', 'category': 'greeting', 'time_of_day': 'morning', 'mood_context': 'negative'},
            {'message': 'Good afternoon! How is your day going so far?', 'category': 'greeting', 'time_of_day': 'afternoon', 'mood_context': 'any'},
            {'message': 'Magandang hapon! Take a moment to breathe.', 'category': 'greeting', 'time_of_day': 'afternoon', 'mood_context': 'any'},
            {'message': 'Halfway through the day. You are doing great.', 'category': 'greeting', 'time_of_day': 'afternoon', 'mood_context': 'any'},
            {'message': 'Good evening! Time to wind down and be kind to yourself.', 'category': 'greeting', 'time_of_day': 'evening', 'mood_context': 'any'},
            {'message': 'Magandang gabi! You made it through another day.', 'category': 'greeting', 'time_of_day': 'evening', 'mood_context': 'any'},
            {'message': 'The day is almost done. Be proud of what you accomplished.', 'category': 'greeting', 'time_of_day': 'evening', 'mood_context': 'any'},
            {'message': 'It is late. Rest is not a reward — it is a necessity.', 'category': 'greeting', 'time_of_day': 'night', 'mood_context': 'any'},
            {'message': 'Still awake? That is okay. Solace is here whenever you need.', 'category': 'greeting', 'time_of_day': 'night', 'mood_context': 'any'},
            {'message': 'The stars are out. Tomorrow will bring new chances.', 'category': 'greeting', 'time_of_day': 'night', 'mood_context': 'negative'},

            # === AFFIRMATIONS ===
            {'message': 'You are enough. You have always been enough.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'Your feelings are valid. All of them.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'You deserve rest, kindness, and peace.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'Progress is not always visible, but it is always happening.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'It is okay to not have everything figured out.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'You are stronger than you think.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'Asking for help is a sign of strength, not weakness.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'You are not your grades. You are not your productivity.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'One step at a time. One breath at a time.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'You are doing better than you think you are.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'Kaya mo yan. Laban lang.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'Mahalaga ka. Always remember that.', 'category': 'affirmation', 'time_of_day': 'any', 'mood_context': 'any'},

            # === QUOTES ===
            {'message': 'You do not have to control your thoughts. You just have to stop letting them control you.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'any', 'author': 'Dan Millman'},
            {'message': 'There is hope, even when your brain tells you there is not.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'negative', 'author': 'John Green'},
            {'message': 'The only way out is through.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'negative', 'author': 'Robert Frost'},
            {'message': 'Be gentle with yourself. You are doing the best you can.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'any', 'author': 'Unknown'},
            {'message': 'Healing is not linear.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'any', 'author': 'Unknown'},
            {'message': 'You are allowed to be both a masterpiece and a work in progress.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'any', 'author': 'Sophia Bush'},
            {'message': 'Not all storms come to disrupt your life. Some come to clear your path.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'negative', 'author': 'Unknown'},
            {'message': 'Start where you are. Use what you have. Do what you can.', 'category': 'quote', 'time_of_day': 'any', 'mood_context': 'any', 'author': 'Arthur Ashe'},

            # === NUDGES (Gentle reminders) ===
            {'message': 'Have you had water today? Hydration helps your mind too.', 'category': 'nudge', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'When was your last break? Even 5 minutes helps.', 'category': 'nudge', 'time_of_day': 'afternoon', 'mood_context': 'any'},
            {'message': 'Have you eaten today? Your brain needs fuel to think clearly.', 'category': 'nudge', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'Try stretching your shoulders. You might be holding tension there.', 'category': 'nudge', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'A short walk can change your entire mood. Try it.', 'category': 'nudge', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'You have not journaled in a while. Want to write something?', 'category': 'nudge', 'time_of_day': 'any', 'mood_context': 'any'},
            {'message': 'It is getting late. Consider wrapping up and resting.', 'category': 'nudge', 'time_of_day': 'night', 'mood_context': 'any'},
            {'message': 'Your phone can wait. Take a screen break.', 'category': 'nudge', 'time_of_day': 'any', 'mood_context': 'any'},

            # === ENCOURAGEMENT (Mood-specific) ===
            {'message': 'That is wonderful! Savor this good feeling.', 'category': 'encouragement', 'time_of_day': 'any', 'mood_context': 'positive'},
            {'message': 'Your positive energy is contagious. Keep shining!', 'category': 'encouragement', 'time_of_day': 'any', 'mood_context': 'positive'},
            {'message': 'What a great mood! What contributed to this? Write it down.', 'category': 'encouragement', 'time_of_day': 'any', 'mood_context': 'positive'},
            {'message': 'I see you are having a tough time. That is okay. This will pass.', 'category': 'encouragement', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'Bad days do not mean a bad life. Tomorrow is a new page.', 'category': 'encouragement', 'time_of_day': 'any', 'mood_context': 'negative'},
            {'message': 'You are not alone in this. Solace is here. Your people are here.', 'category': 'encouragement', 'time_of_day': 'any', 'mood_context': 'negative'},
        ]

        created_count = 0
        for msg_data in messages:
            msg_data.setdefault('author', '')
            _, created = WelcomeMessage.objects.get_or_create(
                message=msg_data['message'],
                defaults=msg_data,
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {created_count} welcome messages!')
        )