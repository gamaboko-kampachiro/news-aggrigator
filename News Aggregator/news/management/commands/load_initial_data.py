from django.core.management.base import BaseCommand
from django.utils.text import slugify
from news.models import Category, Source
from users.models import UserProfile
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Load initial data for the NewsAggregator'

    def handle(self, *args, **options):
        self.stdout.write('Loading initial data...')
        
        # Create categories
        categories_data = [
            {'name': 'Technology', 'icon': '💻', 'description': 'Latest tech news and innovations'},
            {'name': 'Business', 'icon': '💼', 'description': 'Business and finance news'},
            {'name': 'Sports', 'icon': '⚽', 'description': 'Sports news and updates'},
            {'name': 'Entertainment', 'icon': '🎬', 'description': 'Entertainment and celebrity news'},
            {'name': 'Health', 'icon': '🏥', 'description': 'Health and medical news'},
            {'name': 'Science', 'icon': '🔬', 'description': 'Scientific discoveries and research'},
            {'name': 'Politics', 'icon': '🏛️', 'description': 'Political news and updates'},
            {'name': 'World', 'icon': '🌍', 'description': 'International news'},
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'slug': slugify(cat_data['name']),
                    'icon': cat_data['icon'],
                    'description': cat_data['description']
                }
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')
            else:
                self.stdout.write(f'Category already exists: {category.name}')
        
        # Create news sources
        sources_data = [
            {
                'name': 'NewsAPI - Technology',
                'url': 'https://newsapi.org',
                'source_type': 'newsapi',
                'is_active': True
            },
            {
                'name': 'BBC News RSS',
                'url': 'http://feeds.bbci.co.uk/news/rss.xml',
                'source_type': 'rss',
                'is_active': True
            },
            {
                'name': 'TechCrunch RSS',
                'url': 'https://techcrunch.com/feed/',
                'source_type': 'rss',
                'is_active': True
            },
            {
                'name': 'Reuters RSS',
                'url': 'https://www.reuters.com/rssFeed/worldNews',
                'source_type': 'rss',
                'is_active': True
            },
        ]
        
        for source_data in sources_data:
            source, created = Source.objects.get_or_create(
                name=source_data['name'],
                defaults=source_data
            )
            if created:
                self.stdout.write(f'Created source: {source.name}')
            else:
                self.stdout.write(f'Source already exists: {source.name}')
        
        # Create demo user
        demo_user, created = User.objects.get_or_create(
            username='demo',
            defaults={
                'email': 'demo@newsaggregator.com',
                'first_name': 'Demo',
                'last_name': 'User',
                'is_active': True
            }
        )
        
        if created:
            demo_user.set_password('demo123')
            demo_user.save()
            self.stdout.write('Created demo user: demo/demo123')
        else:
            self.stdout.write('Demo user already exists')
        
        # Ensure UserProfile exists for demo user
        profile, created = UserProfile.objects.get_or_create(
            user=demo_user,
            defaults={
                'bio': 'Demo user account for testing NewsAggregator features.',
                'location': 'Demo City',
                'email_notifications': True,
                'newsletter_subscription': True
            }
        )
        
        if created:
            self.stdout.write('Created demo user profile')
        
        self.stdout.write(self.style.SUCCESS('Initial data loaded successfully!'))
        self.stdout.write(self.style.SUCCESS('Demo credentials: demo/demo123'))
        self.stdout.write(self.style.SUCCESS('Admin credentials: admin/123'))