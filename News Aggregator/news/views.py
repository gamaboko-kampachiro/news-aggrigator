from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, F
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Article, Category, SavedArticle, ReadingHistory, Comment, UserPreference
from .utils import NewsProcessor
import json


class HomeView(ListView):
    """Home page with latest news"""
    model = Article
    template_name = 'news/home.html'
    context_object_name = 'articles'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Article.objects.select_related('category', 'source').order_by('-published_at')
        
        # Filter by category if specified
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Search functionality
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query) |
                Q(summary__icontains=search_query)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['featured_articles'] = Article.objects.filter(is_featured=True)[:5]
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_category'] = self.request.GET.get('category', '')
        return context


class ArticleDetailView(DetailView):
    """Article detail view"""
    model = Article
    template_name = 'news/article_detail.html'
    context_object_name = 'article'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    
    def get_object(self):
        article = super().get_object()
        
        # Increment view count
        article.increment_views()
        
        # Track reading history for authenticated users
        if self.request.user.is_authenticated:
            ReadingHistory.objects.get_or_create(
                user=self.request.user,
                article=article
            )
        
        return article
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.get_object()
        
        # Check if user has saved this article
        if self.request.user.is_authenticated:
            context['is_saved'] = SavedArticle.objects.filter(
                user=self.request.user,
                article=article
            ).exists()
        else:
            context['is_saved'] = False
        
        # Get comments
        context['comments'] = Comment.objects.filter(
            article=article,
            is_approved=True,
            parent=None
        ).order_by('created_at')
        
        # Related articles
        context['related_articles'] = Article.objects.filter(
            category=article.category
        ).exclude(id=article.id)[:5]
        
        return context


class CategoryDetailView(ListView):
    """Category page with articles"""
    model = Article
    template_name = 'news/category_detail.html'
    context_object_name = 'articles'
    paginate_by = 20
    
    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Article.objects.filter(category=self.category).order_by('-published_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context


@login_required
def saved_articles(request):
    """User's saved articles"""
    saved_articles = SavedArticle.objects.filter(user=request.user).order_by('-saved_at')
    
    paginator = Paginator(saved_articles, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'saved_articles': page_obj,
        'page_obj': page_obj,
    }
    
    return render(request, 'news/saved_articles.html', context)


@login_required
@require_POST
def toggle_save_article(request):
    """Toggle save/unsave article via AJAX"""
    article_id = request.POST.get('article_id')
    
    try:
        article = Article.objects.get(id=article_id)
        saved_article, created = SavedArticle.objects.get_or_create(
            user=request.user,
            article=article
        )
        
        if not created:
            saved_article.delete()
            is_saved = False
            message = 'Article removed from saved items'
        else:
            is_saved = True
            message = 'Article saved successfully'
        
        return JsonResponse({
            'success': True,
            'is_saved': is_saved,
            'message': message
        })
    
    except Article.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Article not found'
        })


@login_required
@require_POST
def add_comment(request):
    """Add comment to article"""
    article_id = request.POST.get('article_id')
    content = request.POST.get('content')
    parent_id = request.POST.get('parent_id')
    
    try:
        article = Article.objects.get(id=article_id)
        
        parent = None
        if parent_id:
            parent = Comment.objects.get(id=parent_id)
        
        comment = Comment.objects.create(
            article=article,
            user=request.user,
            content=content,
            parent=parent
        )
        
        messages.success(request, 'Your comment has been added!')
        return redirect('news:article_detail', slug=article.slug)
    
    except Article.DoesNotExist:
        messages.error(request, 'Article not found')
        return redirect('news:home')


def search_articles(request):
    """Search articles"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    
    articles = Article.objects.all()
    
    if query:
        articles = articles.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(summary__icontains=query)
        )
    
    if category:
        articles = articles.filter(category__slug=category)
    
    articles = articles.order_by('-published_at')
    
    paginator = Paginator(articles, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'articles': page_obj,
        'page_obj': page_obj,
        'query': query,
        'category': category,
        'categories': Category.objects.all(),
    }
    
    return render(request, 'news/search_results.html', context)


@login_required
def preferences(request):
    """User preferences for personalized feed"""
    user_pref, created = UserPreference.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Update preferences
        selected_categories = request.POST.getlist('categories')
        keywords = request.POST.get('keywords', '')
        articles_per_page = request.POST.get('articles_per_page', 20)
        dark_mode = request.POST.get('dark_mode') == 'on'
        email_notifications = request.POST.get('email_notifications') == 'on'
        
        user_pref.keywords = keywords
        user_pref.articles_per_page = int(articles_per_page)
        user_pref.dark_mode = dark_mode
        user_pref.email_notifications = email_notifications
        user_pref.save()
        
        # Update preferred categories
        user_pref.preferred_categories.clear()
        for cat_id in selected_categories:
            try:
                category = Category.objects.get(id=cat_id)
                user_pref.preferred_categories.add(category)
            except Category.DoesNotExist:
                pass
        
        messages.success(request, 'Your preferences have been updated!')
        return redirect('news:preferences')
    
    context = {
        'user_pref': user_pref,
        'categories': Category.objects.all(),
        'selected_categories': user_pref.preferred_categories.all(),
    }
    
    return render(request, 'news/preferences.html', context)


def personalized_feed(request):
    """Personalized news feed based on user preferences"""
    if not request.user.is_authenticated:
        return redirect('news:home')
    
    user_pref, created = UserPreference.objects.get_or_create(user=request.user)
    
    # Start with all articles
    articles = Article.objects.select_related('category', 'source')
    
    # Filter by preferred categories
    preferred_categories = user_pref.preferred_categories.all()
    if preferred_categories:
        articles = articles.filter(category__in=preferred_categories)
    
    # Filter by keywords
    keywords = user_pref.get_keywords_list()
    if keywords:
        keyword_q = Q()
        for keyword in keywords:
            keyword_q |= (
                Q(title__icontains=keyword) |
                Q(content__icontains=keyword) |
                Q(summary__icontains=keyword)
            )
        articles = articles.filter(keyword_q)
    
    # Exclude blacklisted sources
    blacklisted_sources = user_pref.blacklisted_sources.all()
    if blacklisted_sources:
        articles = articles.exclude(source__in=blacklisted_sources)
    
    articles = articles.order_by('-published_at')
    
    paginator = Paginator(articles, user_pref.articles_per_page)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'articles': page_obj,
        'page_obj': page_obj,
        'is_personalized': True,
    }
    
    return render(request, 'news/personalized_feed.html', context)


def refresh_news(request):
    """Manually trigger news refresh (admin only)"""
    if not request.user.is_superuser:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('news:home')
    
    try:
        processor = NewsProcessor()
        total_processed = processor.fetch_and_process_news()
        messages.success(request, f'Successfully fetched and processed {total_processed} new articles!')
    except Exception as e:
        messages.error(request, f'Error fetching news: {str(e)}')
    
    return redirect('news:home')
