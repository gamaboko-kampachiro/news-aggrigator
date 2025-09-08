from django.core.management.base import BaseCommand
from django.utils import timezone
from news.utils import NewsProcessor
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Fetch latest news from configured sources'

    def add_arguments(self, parser):
        parser.add_argument(
            '--source',
            type=str,
            help='Specify source to fetch from (newsapi, rss, all)',
            default='all'
        )
        parser.add_argument(
            '--category',
            type=str,
            help='Fetch news for specific category only'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS(f'Starting news fetch at {timezone.now()}'))
        
        processor = NewsProcessor()
        
        try:
            total_processed = processor.fetch_and_process_news()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully processed {total_processed} articles'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error during news fetch: {e}')
            )
            logger.error(f'News fetch failed: {e}')
            
        self.stdout.write(self.style.SUCCESS(f'News fetch completed at {timezone.now()}'))