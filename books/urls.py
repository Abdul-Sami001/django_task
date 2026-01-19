"""
URL configuration for the books app.

This module defines all URL patterns for books, reviews, and authentication endpoints.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import BookViewSet, ReviewViewSet, AnalyticsViewSet
from .auth_views import (
    UserRegistrationView,
    CustomTokenObtainPairView,
    UserProfileView
)

# Create a router and register viewsets
router = DefaultRouter()
router.register(r'books', BookViewSet, basename='book')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'analytics', AnalyticsViewSet, basename='analytics')

app_name = 'books'

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', UserRegistrationView.as_view(), name='register'),
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/profile/', UserProfileView.as_view(), name='user_profile'),
    
    # Include router URLs (books and reviews)
    path('', include(router.urls)),
]
