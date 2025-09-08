from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    """Categories for news articles"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='📰')  # Emoji or icon class
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('news:category_detail', kwargs={'slug': self.slug})


class Source(models.Model):
    """News sources (APIs, RSS feeds, websites)"""
    name = models.CharField(max_length=200)
    url = models.URLField()
    api_key = models.CharField(max_length=200, blank=True)
    source_type = models.CharField(max_length=50, choices=[
        ('newsapi', 'NewsAPI'),
        ('rss', 'RSS Feed'),
        ('scraper', 'Web Scraper'),
    ])
    is_active = models.BooleanField(default=True)
    last_fetched = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class Article(models.Model):
    """News articles"""
    title = models.CharField(max_length=500)
    slug = models.SlugField(max_length=500, unique=True)
    content = models.TextField()
    summary = models.TextField(blank=True)
    author = models.CharField(max_length=200, blank=True)
    url = models.URLField(unique=True)  # Original article URL
    image_url = models.URLField(blank=True)
    
    # Relationships
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    source = models.ForeignKey(Source, on_delete=models.CASCADE)
    
    # Metadata
    published_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-published_at']
        indexes = [
            models.Index(fields=['-published_at']),
            models.Index(fields=['category']),
            models.Index(fields=['is_featured']),
        ]
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('news:article_detail', kwargs={'slug': self.slug})
    
    def increment_views(self):
        self.views_count += 1
        self.save(update_fields=['views_count'])


class SavedArticle(models.Model):
    """User saved articles"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)  # User notes about the article
    
    class Meta:
        unique_together = ['user', 'article']
        ordering = ['-saved_at']
    
    def __str__(self):
        return f"{self.user.username} saved {self.article.title}"


class ReadingHistory(models.Model):
    """Track user reading behavior for personalization"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    read_at = models.DateTimeField(auto_now_add=True)
    time_spent = models.PositiveIntegerField(default=0)  # seconds
    
    class Meta:
        unique_together = ['user', 'article']
        ordering = ['-read_at']
    
    def __str__(self):
        return f"{self.user.username} read {self.article.title}"


class UserPreference(models.Model):
    """User preferences for personalized feeds"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    preferred_categories = models.ManyToManyField(Category, blank=True)
    keywords = models.TextField(blank=True, help_text="Comma-separated keywords")
    blacklisted_sources = models.ManyToManyField(Source, blank=True)
    email_notifications = models.BooleanField(default=False)
    dark_mode = models.BooleanField(default=False)
    articles_per_page = models.PositiveIntegerField(default=20)
    
    def __str__(self):
        return f"{self.user.username}'s preferences"
    
    def get_keywords_list(self):
        return [k.strip() for k in self.keywords.split(',') if k.strip()]


class Comment(models.Model):
    """Comments on articles"""
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_approved = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment by {self.user.username} on {self.article.title}"
    
    def is_reply(self):
        return self.parent is not None
