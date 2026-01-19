"""
Admin configuration for the Book Review Platform.

This module registers models with the Django admin interface
and configures their display options.
"""
from django.contrib import admin
from .models import Book, Review


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """
    Admin interface configuration for Book model.
    
    Provides a user-friendly interface for managing books in the admin panel.
    """
    list_display = ['id', 'title', 'author', 'published_date', 'isbn', 'created_at']
    list_filter = ['author', 'published_date', 'created_at']
    search_fields = ['title', 'author', 'isbn']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'author', 'published_date', 'isbn')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """
    Admin interface configuration for Review model.
    
    Provides a user-friendly interface for managing reviews in the admin panel.
    """
    list_display = ['id', 'book', 'user', 'rating', 'created_at', 'updated_at']
    list_filter = ['rating', 'created_at', 'book', 'user']
    search_fields = ['book__title', 'user__username', 'review_text']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at', '-rating']
    
    fieldsets = (
        ('Review Information', {
            'fields': ('book', 'user', 'rating', 'review_text')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """
        Optimize queryset by selecting related objects.
        
        Args:
            request: HTTP request object
            
        Returns:
            Optimized QuerySet with related objects pre-fetched
        """
        queryset = super().get_queryset(request)
        return queryset.select_related('book', 'user')
