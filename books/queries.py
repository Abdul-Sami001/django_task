"""
Complex ORM queries for the Book Review Platform.

This module contains optimized database queries for common operations
that require aggregations, annotations, and complex filtering.
"""
from django.db.models import Avg, Count, Q
from django.contrib.auth.models import User
from .models import Book, Review


def get_top_rated_books(limit: int = 3):
    """
    Get the top N books with the highest average rating.
    
    Returns books with their title, average rating, and number of reviews.
    Only includes books that have at least one review.
    
    Args:
        limit: Number of top books to return (default: 3)
        
    Returns:
        QuerySet of Book objects annotated with:
            - average_rating: Average rating across all reviews
            - review_count: Total number of reviews for the book
            
    Example:
        >>> top_books = get_top_rated_books(3)
        >>> for book in top_books:
        ...     print(f"{book.title}: {book.average_rating} ({book.review_count} reviews)")
    """
    return Book.objects.annotate(
        average_rating=Avg('reviews__rating'),
        review_count=Count('reviews')
    ).filter(
        review_count__gt=0  # Only include books with at least one review
    ).order_by(
        '-average_rating',  # Order by highest rating first
        '-review_count'    # Secondary sort by review count
    )[:limit]


def get_users_with_more_than_n_reviews(min_reviews: int = 5):
    """
    Get all users who have reviewed more than N books.
    
    Returns users with their username (as name), email, and review count.
    
    Args:
        min_reviews: Minimum number of reviews required (default: 5)
        
    Returns:
        QuerySet of User objects annotated with:
            - review_count: Total number of reviews written by the user
            - name: Username (mapped to 'name' for API consistency)
            
    Example:
        >>> active_users = get_users_with_more_than_n_reviews(5)
        >>> for user in active_users:
        ...     print(f"{user.username}: {user.review_count} reviews")
    """
    return User.objects.annotate(
        review_count=Count('reviews')
    ).filter(
        review_count__gt=min_reviews
    ).order_by(
        '-review_count'  # Order by most reviews first
    ).values(
        'id', 'username', 'email', 'review_count'
    )


def get_most_active_reviewer():
    """
    Get the user with the maximum number of reviews.
    
    Returns the single most active reviewer (user with most reviews).
    If multiple users have the same maximum count, returns the first one.
    
    Returns:
        User object annotated with:
            - review_count: Total number of reviews written
            - name: Username (mapped to 'name' for API consistency)
        Returns None if no reviews exist.
        
    Example:
        >>> reviewer = get_most_active_reviewer()
        >>> if reviewer:
        ...     print(f"Most active: {reviewer.username} with {reviewer.review_count} reviews")
    """
    return User.objects.annotate(
        review_count=Count('reviews')
    ).filter(
        review_count__gt=0  # Only include users who have written reviews
    ).order_by(
        '-review_count'  # Order by most reviews first
    ).first()


def get_book_reviews_with_reviewer_info(book_id: int):
    """
    Get all reviews for a specific book with reviewer information.
    
    Returns reviews sorted by highest rating first, including reviewer's
    username (as name) and email.
    
    Args:
        book_id: Primary key of the book
        
    Returns:
        QuerySet of Review objects with:
            - All review fields (rating, review_text, created_at, etc.)
            - user: User object with username and email
            - Ordered by rating (descending), then by created_at (descending)
            
    Example:
        >>> reviews = get_book_reviews_with_reviewer_info(book_id=1)
        >>> for review in reviews:
        ...     print(f"{review.user.username}: {review.rating} - {review.review_text}")
    """
    return Review.objects.filter(
        book_id=book_id
    ).select_related(
        'user',  # Optimize query by selecting related user data
        'book'   # Also select book data for efficiency
    ).order_by(
        '-rating',      # Highest rating first
        '-created_at'  # Most recent first for same rating
    )


def get_book_statistics(book_id: int):
    """
    Get aggregated statistics for a specific book.
    
    This is a helper function that provides additional book statistics
    including average rating and total review count.
    
    Args:
        book_id: Primary key of the book
        
    Returns:
        Dictionary with:
            - average_rating: Average rating (float or None)
            - review_count: Total number of reviews (int)
            - book: Book object
            
    Example:
        >>> stats = get_book_statistics(book_id=1)
        >>> print(f"Average rating: {stats['average_rating']}, Reviews: {stats['review_count']}")
    """
    book = Book.objects.get(pk=book_id)
    reviews = Review.objects.filter(book=book)
    
    return {
        'book': book,
        'average_rating': reviews.aggregate(Avg('rating'))['rating__avg'],
        'review_count': reviews.count()
    }
