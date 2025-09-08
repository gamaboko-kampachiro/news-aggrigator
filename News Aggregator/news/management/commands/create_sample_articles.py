from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.utils import timezone
from news.models import Category, Source, Article
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Create sample news articles for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample news articles...')
        
        # Sample articles data
        sample_articles = [
            {
                'title': 'Revolutionary AI Technology Transforms Healthcare Industry',
                'summary': 'New artificial intelligence breakthrough promises to revolutionize medical diagnosis and treatment protocols.',
                'content': 'In a groundbreaking development, researchers have unveiled an AI system that can diagnose diseases with 99% accuracy. The technology combines machine learning algorithms with advanced imaging techniques to provide rapid and precise medical assessments. Healthcare professionals worldwide are expressing excitement about the potential impact of this innovation on patient care and treatment outcomes.',
                'category': 'Technology',
                'author': 'Dr. Sarah Johnson',
                'image_url': 'https://images.unsplash.com/photo-1559757148-5c350d0d3c56?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Global Climate Summit Reaches Historic Agreement',
                'summary': 'World leaders unite to commit to ambitious climate action plans and carbon neutrality goals.',
                'content': 'At the latest international climate summit, representatives from 195 countries reached a landmark agreement on climate action. The pact includes binding commitments to reduce carbon emissions by 50% within the next decade and achieve net-zero emissions by 2050. Environmental activists are cautiously optimistic about the implementation of these ambitious goals.',
                'category': 'World',
                'author': 'Michael Chen',
                'image_url': 'https://images.unsplash.com/photo-1569163139394-de4e5f43e4e3?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Space Exploration Milestone: Mars Mission Success',
                'summary': 'NASA announces successful deployment of advanced rover on Mars surface with groundbreaking discoveries.',
                'content': 'The latest Mars mission has achieved unprecedented success with the deployment of the most advanced rover ever sent to the Red Planet. The rover has already transmitted high-resolution images and begun collecting soil samples that could provide crucial insights into the possibility of past or present life on Mars. Scientists are analyzing the data and preparing for follow-up missions.',
                'category': 'Science',
                'author': 'Dr. Emily Rodriguez',
                'image_url': 'https://images.unsplash.com/photo-1446776877081-d282a0f896e2?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Tech Giants Report Record Quarterly Earnings',
                'summary': 'Major technology companies exceed expectations with strong financial performance and future growth projections.',
                'content': 'Leading technology companies have reported record-breaking quarterly earnings, driven by increased demand for cloud services, artificial intelligence solutions, and digital transformation initiatives. Market analysts are optimistic about continued growth in the tech sector, despite ongoing global economic uncertainties.',
                'category': 'Business',
                'author': 'Jennifer Wang',
                'image_url': 'https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Olympic Games Set New Viewership Records',
                'summary': 'Latest Olympic Games attract billions of viewers worldwide with spectacular performances and inspiring stories.',
                'content': 'The recent Olympic Games have shattered all previous viewership records, with over 3 billion people tuning in to watch the spectacular sporting events. Athletes from around the world delivered extraordinary performances, breaking multiple world records and creating unforgettable moments that will be remembered for generations.',
                'category': 'Sports',
                'author': 'Mark Thompson',
                'image_url': 'https://images.unsplash.com/photo-1461896836934-ffe607ba8211?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Breakthrough Treatment Shows Promise for Alzheimer Disease',
                'summary': 'New medical research reveals potential breakthrough in treating neurodegenerative diseases.',
                'content': 'Researchers at leading medical institutions have announced promising results from clinical trials of a new treatment for Alzheimer disease. The experimental therapy shows significant improvement in cognitive function and may slow the progression of the disease. If approved, this treatment could transform the lives of millions of patients and their families worldwide.',
                'category': 'Health',
                'author': 'Dr. Lisa Martinez',
                'image_url': 'https://images.unsplash.com/photo-1559757175-0eb30cd8c063?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Blockbuster Movie Breaks Global Box Office Records',
                'summary': 'Latest superhero film shatters international box office records and receives critical acclaim.',
                'content': 'The newest installment in a popular superhero franchise has broken numerous box office records worldwide, earning over $500 million in its opening weekend. Critics and audiences alike are praising the film for its innovative visual effects, compelling storyline, and outstanding performances by the ensemble cast.',
                'category': 'Entertainment',
                'author': 'Alex Rivera',
                'image_url': 'https://images.unsplash.com/photo-1489599317830-3cc14d2395d8?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
            {
                'title': 'Election Results Shape Political Landscape',
                'summary': 'Recent elections bring significant changes to government composition and policy directions.',
                'content': 'The latest round of elections has resulted in significant shifts in the political landscape, with several key races decided by narrow margins. Analysts are examining the implications of these results for future policy decisions and governance approaches. Voter turnout reached record levels, indicating high civic engagement.',
                'category': 'Politics',
                'author': 'Robert Davis',
                'image_url': 'https://images.unsplash.com/photo-1558008258-3256797b43f3?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
            },
        ]
        
        # Get categories and sources
        categories = {cat.name: cat for cat in Category.objects.all()}
        source = Source.objects.first()
        
        if not source:
            self.stdout.write(self.style.ERROR('No sources found. Please run load_initial_data first.'))
            return
        
        created_count = 0
        for i, article_data in enumerate(sample_articles):
            # Check if article already exists
            if not Article.objects.filter(title=article_data['title']).exists():
                category = categories.get(article_data['category'])
                
                # Create the article
                article = Article.objects.create(
                    title=article_data['title'],
                    slug=slugify(article_data['title']),
                    content=article_data['content'],
                    summary=article_data['summary'],
                    author=article_data['author'],
                    url=f'https://example.com/article-{i+1}',
                    image_url=article_data['image_url'],
                    category=category,
                    source=source,
                    published_at=timezone.now() - timedelta(hours=random.randint(1, 72)),
                    is_featured=random.choice([True, False]),
                    views_count=random.randint(100, 5000)
                )
                
                created_count += 1
                self.stdout.write(f'Created article: {article.title}')
            else:
                self.stdout.write(f'Article already exists: {article_data["title"]}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} sample articles!')
        )