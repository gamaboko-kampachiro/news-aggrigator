import requests
import feedparser
import logging
from datetime import datetime, timezone
from django.utils.text import slugify
from django.conf import settings
from news.models import Article, Category, Source

logger = logging.getLogger(__name__)


class NewsAPIClient:
    """Client for fetching news from NewsAPI"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or getattr(settings, 'NEWS_API_KEY', None)
        self.base_url = 'https://newsapi.org/v2'
        
    def fetch_top_headlines(self, category=None, country='us', page_size=100):
        """Fetch top headlines from NewsAPI"""
        if not self.api_key:
            logger.error("NewsAPI key not configured")
            return []
            
        url = f"{self.base_url}/top-headlines"
        params = {
            'apiKey': self.api_key,
            'country': country,
            'pageSize': page_size,
        }
        
        if category:
            params['category'] = category
            
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'ok':
                return data.get('articles', [])
            else:
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching news from NewsAPI: {e}")
            return []
    
    def fetch_everything(self, query, language='en', sort_by='publishedAt', page_size=100):
        """Fetch articles by query from NewsAPI"""
        if not self.api_key:
            logger.error("NewsAPI key not configured")
            return []
            
        url = f"{self.base_url}/everything"
        params = {
            'apiKey': self.api_key,
            'q': query,
            'language': language,
            'sortBy': sort_by,
            'pageSize': page_size,
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'ok':
                return data.get('articles', [])
            else:
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching news from NewsAPI: {e}")
            return []


class RSSFeedClient:
    """Client for fetching news from RSS feeds"""
    
    def fetch_feed(self, url):
        """Fetch articles from RSS feed"""
        try:
            feed = feedparser.parse(url)
            
            if feed.bozo:
                logger.warning(f"RSS feed parsing warning for {url}: {feed.bozo_exception}")
            
            articles = []
            for entry in feed.entries:
                article_data = {
                    'title': entry.get('title', ''),
                    'description': entry.get('description', '') or entry.get('summary', ''),
                    'url': entry.get('link', ''),
                    'published_at': self._parse_date(entry.get('published')),
                    'author': entry.get('author', ''),
                }
                articles.append(article_data)
            
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching RSS feed {url}: {e}")
            return []
    
    def _parse_date(self, date_string):
        """Parse date string to datetime object"""
        if not date_string:
            return datetime.now(timezone.utc)
            
        try:
            # Try parsing common RSS date formats
            for fmt in ['%a, %d %b %Y %H:%M:%S %z', '%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%d %H:%M:%S']:
                try:
                    return datetime.strptime(date_string, fmt)
                except ValueError:
                    continue
            
            # If all formats fail, return current time
            logger.warning(f"Could not parse date: {date_string}")
            return datetime.now(timezone.utc)
            
        except Exception as e:
            logger.error(f"Error parsing date {date_string}: {e}")
            return datetime.now(timezone.utc)


class NewsProcessor:
    """Process and save news articles to database"""
    
    def __init__(self):
        self.newsapi_client = NewsAPIClient()
        self.rss_client = RSSFeedClient()
    
    def process_newsapi_articles(self, articles, source_name="NewsAPI", category_name=None):
        """Process articles from NewsAPI"""
        processed_count = 0
        
        # Get or create source
        source, _ = Source.objects.get_or_create(
            name=source_name,
            defaults={
                'url': 'https://newsapi.org',
                'source_type': 'newsapi',
                'is_active': True
            }
        )
        
        # Get or create category
        category = None
        if category_name:
            category, _ = Category.objects.get_or_create(
                name=category_name.title(),
                defaults={
                    'slug': slugify(category_name),
                    'description': f'News articles about {category_name}'
                }
            )
        
        for article_data in articles:
            try:
                # Skip articles without title or URL
                if not article_data.get('title') or not article_data.get('url'):
                    continue
                
                # Check if article already exists
                if Article.objects.filter(url=article_data['url']).exists():
                    continue
                
                # Parse published date
                published_at = self._parse_newsapi_date(article_data.get('publishedAt'))
                
                # Create article
                article = Article.objects.create(
                    title=article_data['title'][:500],
                    slug=self._generate_unique_slug(article_data['title']),
                    content=article_data.get('content', '') or article_data.get('description', ''),
                    summary=article_data.get('description', '')[:500] if article_data.get('description') else '',
                    author=article_data.get('author', '')[:200] if article_data.get('author') else '',
                    url=article_data['url'],
                    image_url=article_data.get('urlToImage', ''),
                    category=category,
                    source=source,
                    published_at=published_at,
                )
                
                processed_count += 1
                logger.info(f"Created article: {article.title}")
                
            except Exception as e:
                logger.error(f"Error processing article {article_data.get('title', 'Unknown')}: {e}")
                continue
        
        # Update source last_fetched
        source.last_fetched = datetime.now(timezone.utc)
        source.save()
        
        return processed_count
    
    def process_rss_articles(self, articles, source_name, source_url, category_name=None):
        """Process articles from RSS feed"""
        processed_count = 0
        
        # Get or create source
        source, _ = Source.objects.get_or_create(
            name=source_name,
            defaults={
                'url': source_url,
                'source_type': 'rss',
                'is_active': True
            }
        )
        
        # Get or create category
        category = None
        if category_name:
            category, _ = Category.objects.get_or_create(
                name=category_name.title(),
                defaults={
                    'slug': slugify(category_name),
                    'description': f'News articles about {category_name}'
                }
            )
        
        for article_data in articles:
            try:
                # Skip articles without title or URL
                if not article_data.get('title') or not article_data.get('url'):
                    continue
                
                # Check if article already exists
                if Article.objects.filter(url=article_data['url']).exists():
                    continue
                
                # Create article
                article = Article.objects.create(
                    title=article_data['title'][:500],
                    slug=self._generate_unique_slug(article_data['title']),
                    content=article_data.get('description', ''),
                    summary=article_data.get('description', '')[:500] if article_data.get('description') else '',
                    author=article_data.get('author', '')[:200] if article_data.get('author') else '',
                    url=article_data['url'],
                    category=category,
                    source=source,
                    published_at=article_data.get('published_at', datetime.now(timezone.utc)),
                )
                
                processed_count += 1
                logger.info(f"Created article: {article.title}")
                
            except Exception as e:
                logger.error(f"Error processing article {article_data.get('title', 'Unknown')}: {e}")
                continue
        
        # Update source last_fetched
        source.last_fetched = datetime.now(timezone.utc)
        source.save()
        
        return processed_count
    
    def _parse_newsapi_date(self, date_string):
        """Parse NewsAPI date format"""
        if not date_string:
            return datetime.now(timezone.utc)
        
        try:
            # NewsAPI uses ISO format: 2023-12-01T10:30:00Z
            return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        except ValueError:
            logger.warning(f"Could not parse NewsAPI date: {date_string}")
            return datetime.now(timezone.utc)
    
    def _generate_unique_slug(self, title):
        """Generate unique slug for article"""
        base_slug = slugify(title)[:50]  # Limit length
        slug = base_slug
        counter = 1
        
        while Article.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        return slug

    def fetch_and_process_news(self):
        """Fetch and process news from all active sources"""
        total_processed = 0
        
        # Fetch from NewsAPI
        categories = ['technology', 'business', 'health', 'science', 'sports', 'entertainment']
        
        for category in categories:
            try:
                articles = self.newsapi_client.fetch_top_headlines(category=category)
                processed = self.process_newsapi_articles(articles, f"NewsAPI - {category.title()}", category)
                total_processed += processed
                logger.info(f"Processed {processed} articles from NewsAPI {category}")
            except Exception as e:
                logger.error(f"Error fetching NewsAPI {category}: {e}")
        
        # Fetch from RSS feeds (example feeds)
        rss_feeds = [
            {'name': 'BBC Technology', 'url': 'http://feeds.bbci.co.uk/news/technology/rss.xml', 'category': 'Technology'},
            {'name': 'TechCrunch', 'url': 'https://techcrunch.com/feed/', 'category': 'Technology'},
            {'name': 'Reuters World', 'url': 'https://www.reuters.com/rssFeed/worldNews', 'category': 'World'},
        ]
        
        for feed_info in rss_feeds:
            try:
                articles = self.rss_client.fetch_feed(feed_info['url'])
                processed = self.process_rss_articles(
                    articles, 
                    feed_info['name'], 
                    feed_info['url'], 
                    feed_info['category']
                )
                total_processed += processed
                logger.info(f"Processed {processed} articles from {feed_info['name']}")
            except Exception as e:
                logger.error(f"Error fetching RSS feed {feed_info['name']}: {e}")
        
        return total_processed