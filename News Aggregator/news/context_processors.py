from news.models import Category

def news_context(request):
    """Add news-related context to all templates"""
    return {
        'categories': Category.objects.all()[:10],  # Limit to avoid too many queries
    }