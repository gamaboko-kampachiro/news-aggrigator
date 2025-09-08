from django.urls import path
from . import views

app_name = 'news'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('article/<slug:slug>/', views.ArticleDetailView.as_view(), name='article_detail'),
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    path('search/', views.search_articles, name='search'),
    path('saved/', views.saved_articles, name='saved_articles'),
    path('preferences/', views.preferences, name='preferences'),
    path('personalized/', views.personalized_feed, name='personalized_feed'),
    path('refresh-news/', views.refresh_news, name='refresh_news'),
    
    # AJAX endpoints
    path('api/toggle-save/', views.toggle_save_article, name='toggle_save_article'),
    path('api/add-comment/', views.add_comment, name='add_comment'),
]