from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Category, Source, Article, SavedArticle, ReadingHistory, UserPreference, Comment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'article_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at']
    
    def article_count(self, obj):
        return obj.article_set.count()
    article_count.short_description = 'Articles'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('article_set')


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'source_type', 'is_active', 'article_count', 'last_fetched', 'created_at']
    list_filter = ['source_type', 'is_active', 'created_at', 'last_fetched']
    search_fields = ['name', 'url']
    readonly_fields = ['last_fetched', 'created_at']
    list_editable = ['is_active']
    
    def article_count(self, obj):
        return obj.article_set.count()
    article_count.short_description = 'Articles'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('article_set')


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ['user', 'created_at']
    fields = ['user', 'content', 'is_approved', 'created_at']


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'source', 'author', 'published_at', 'views_count', 'is_featured', 'created_at']
    list_filter = ['category', 'source', 'is_featured', 'published_at', 'created_at']
    search_fields = ['title', 'content', 'author']
    readonly_fields = ['slug', 'views_count', 'created_at', 'updated_at', 'article_preview']
    list_editable = ['is_featured']
    date_hierarchy = 'published_at'
    ordering = ['-published_at']
    inlines = [CommentInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'category', 'source')
        }),
        ('Content', {
            'fields': ('summary', 'content', 'author', 'url', 'image_url', 'article_preview')
        }),
        ('Publishing', {
            'fields': ('published_at', 'is_featured')
        }),
        ('Statistics', {
            'fields': ('views_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def article_preview(self, obj):
        if obj.image_url:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 200px;" />',
                obj.image_url
            )
        return 'No image'
    article_preview.short_description = 'Image Preview'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category', 'source')
    
    actions = ['mark_as_featured', 'mark_as_not_featured']
    
    def mark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} articles marked as featured.')
    mark_as_featured.short_description = "Mark selected articles as featured"
    
    def mark_as_not_featured(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, f'{updated} articles unmarked as featured.')
    mark_as_not_featured.short_description = "Unmark selected articles as featured"


@admin.register(SavedArticle)
class SavedArticleAdmin(admin.ModelAdmin):
    list_display = ['user', 'article_title', 'saved_at']
    list_filter = ['saved_at']
    search_fields = ['user__username', 'article__title']
    readonly_fields = ['saved_at']
    raw_id_fields = ['user', 'article']
    
    def article_title(self, obj):
        return obj.article.title[:50] + '...' if len(obj.article.title) > 50 else obj.article.title
    article_title.short_description = 'Article'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'article')


@admin.register(ReadingHistory)
class ReadingHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'article_title', 'time_spent_minutes', 'read_at']
    list_filter = ['read_at']
    search_fields = ['user__username', 'article__title']
    readonly_fields = ['read_at']
    raw_id_fields = ['user', 'article']
    
    def article_title(self, obj):
        return obj.article.title[:50] + '...' if len(obj.article.title) > 50 else obj.article.title
    article_title.short_description = 'Article'
    
    def time_spent_minutes(self, obj):
        return f"{obj.time_spent // 60}m {obj.time_spent % 60}s"
    time_spent_minutes.short_description = 'Time Spent'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'article')


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'preferred_categories_list', 'dark_mode', 'email_notifications', 'articles_per_page']
    list_filter = ['dark_mode', 'email_notifications']
    search_fields = ['user__username']
    filter_horizontal = ['preferred_categories', 'blacklisted_sources']
    
    def preferred_categories_list(self, obj):
        return ', '.join([cat.name for cat in obj.preferred_categories.all()[:3]])
    preferred_categories_list.short_description = 'Preferred Categories'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user').prefetch_related('preferred_categories')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'article_title', 'content_preview', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'created_at']
    search_fields = ['user__username', 'article__title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_approved']
    raw_id_fields = ['user', 'article', 'parent']
    
    def article_title(self, obj):
        return obj.article.title[:30] + '...' if len(obj.article.title) > 30 else obj.article.title
    article_title.short_description = 'Article'
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'article')
    
    actions = ['approve_comments', 'disapprove_comments']
    
    def approve_comments(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} comments approved.')
    approve_comments.short_description = "Approve selected comments"
    
    def disapprove_comments(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} comments disapproved.')
    disapprove_comments.short_description = "Disapprove selected comments"


# Customize admin site header and title
admin.site.site_header = "NewsAggregator Admin"
admin.site.site_title = "NewsAggregator Admin Portal"
admin.site.index_title = "Welcome to NewsAggregator Administration"
