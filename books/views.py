"""
API Views for the Book Review Platform.

This module contains all REST API views for books and reviews.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import Book, Review
from .serializers import (
    BookSerializer,
    ReviewSerializer,
    TopRatedBookSerializer,
    ActiveUserSerializer,
    MostActiveReviewerSerializer
)
from .queries import (
    get_top_rated_books,
    get_book_reviews_with_reviewer_info,
    get_users_with_more_than_n_reviews,
    get_most_active_reviewer
)


class BookViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Book model.
    
    Provides CRUD operations for books:
    - List all books (GET /api/books/)
    - Create a new book (POST /api/books/)
    - Retrieve a specific book (GET /api/books/{id}/)
    - Update a book (PUT /api/books/{id}/)
    - Delete a book (DELETE /api/books/{id}/)
    - Get top-rated books (GET /api/books/top-rated/)
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    @extend_schema(
        summary="Get top-rated books",
        description="Returns the top 3 books with the highest average rating, "
                    "including average rating and review count.",
        responses={200: TopRatedBookSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='top-rated')
    def top_rated(self, request):
        """
        Get the top 3 highest-rated books.
        
        Returns books with their average rating and review count,
        sorted by highest average rating first.
        
        Returns:
            Response with list of top-rated books
        """
        top_books = get_top_rated_books(limit=3)
        
        # Serialize the results
        serializer = TopRatedBookSerializer(top_books, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="List all books",
        description="Returns a paginated list of all books in the system.",
        responses={200: BookSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        """List all books with pagination."""
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Create a new book",
        description="Creates a new book in the system. ISBN must be unique.",
        responses={
            201: BookSerializer,
            400: "Bad Request - Validation errors"
        }
    )
    def create(self, request, *args, **kwargs):
        """Create a new book."""
        return super().create(request, *args, **kwargs)

    @extend_schema(
        summary="Retrieve a book",
        description="Returns details of a specific book by ID.",
        responses={200: BookSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        """Retrieve a specific book."""
        return super().retrieve(request, *args, **kwargs)


class ReviewViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Review model.
    
    Provides operations for reviews:
    - Create a review for a book (POST /api/books/{book_id}/reviews/)
    - List reviews for a book (GET /api/books/{book_id}/reviews/)
    - Retrieve a specific review (GET /api/reviews/{id}/)
    - Update a review (PUT /api/reviews/{id}/)
    - Delete a review (DELETE /api/reviews/{id}/)
    """
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Filter reviews by book_id if provided in URL.
        
        Returns:
            QuerySet filtered by book_id if provided, otherwise all reviews
        """
        queryset = Review.objects.all()
        book_id = self.request.query_params.get('book_id', None)
        
        if book_id:
            queryset = queryset.filter(book_id=book_id)
        
        return queryset.select_related('user', 'book')

    @extend_schema(
        summary="Create a review for a book",
        description="Creates a new review for a specific book. "
                    "Each user can only review a book once.",
        request=ReviewSerializer,
        responses={
            201: ReviewSerializer,
            400: "Bad Request - User has already reviewed this book or validation errors"
        },
        parameters=[
            OpenApiParameter(
                name='book_id',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.PATH,
                description='ID of the book to review'
            )
        ]
    )
    def create(self, request, book_id=None):
        """
        Create a review for a book.
        
        The book_id can be provided in the URL path or in the request data.
        Automatically sets the user to the current authenticated user.
        
        Args:
            request: HTTP request object
            book_id: Optional book ID from URL path
            
        Returns:
            Response with created review data or error
        """
        # Get book_id from URL path or request data
        if book_id:
            request.data['book'] = book_id
        elif 'book' not in request.data:
            return Response(
                {"error": "book field is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check if user has already reviewed this book
        book_id = serializer.validated_data['book'].id
        if Review.objects.filter(user=request.user, book_id=book_id).exists():
            return Response(
                {"error": "You have already reviewed this book. Each user can only review a book once."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer.save(user=request.user)
        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    @extend_schema(
        summary="List reviews for a book",
        description="Returns a paginated list of reviews for a specific book, "
                    "sorted by highest rating first.",
        responses={200: ReviewSerializer(many=True)},
        parameters=[
            OpenApiParameter(
                name='book_id',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Filter reviews by book ID'
            )
        ]
    )
    def list(self, request, *args, **kwargs):
        """
        List reviews, optionally filtered by book_id.
        
        If book_id is provided, returns reviews for that book,
        sorted by highest rating first.
        
        Returns:
            Response with paginated list of reviews
        """
        book_id = request.query_params.get('book_id', None)
        
        if book_id:
            try:
                book = Book.objects.get(pk=book_id)
                reviews = get_book_reviews_with_reviewer_info(book_id)
                page = self.paginate_queryset(reviews)
                
                if page is not None:
                    serializer = self.get_serializer(page, many=True)
                    return self.get_paginated_response(serializer.data)
                
                serializer = self.get_serializer(reviews, many=True)
                return Response(serializer.data)
            except Book.DoesNotExist:
                return Response(
                    {"error": f"Book with id {book_id} does not exist"},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # If no book_id, return all reviews
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Retrieve a review",
        description="Returns details of a specific review by ID.",
        responses={200: ReviewSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        """Retrieve a specific review."""
        return super().retrieve(request, *args, **kwargs)


class AnalyticsViewSet(viewsets.ViewSet):
    """
    ViewSet for analytics and statistics endpoints.
    
    Provides endpoints for:
    - Get users with more than N reviews
    - Get most active reviewer
    """
    permission_classes = [IsAuthenticatedOrReadOnly]

    @extend_schema(
        summary="Get users with more than N reviews",
        description="Returns all users who have reviewed more than the specified number of books. "
                    "Default is 5 reviews. Returns user name (username) and review count.",
        parameters=[
            OpenApiParameter(
                name='min_reviews',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Minimum number of reviews required (default: 5)',
                required=False
            )
        ],
        responses={200: ActiveUserSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], url_path='active-users')
    def active_users(self, request):
        """
        Get all users who have reviewed more than N books.
        
        Query Parameters:
            min_reviews (int): Minimum number of reviews (default: 5)
        
        Returns:
            Response with list of active users and their review counts
        """
        min_reviews = int(request.query_params.get('min_reviews', 5))
        active_users = get_users_with_more_than_n_reviews(min_reviews=min_reviews)
        
        # Convert values() queryset to list of dicts with 'name' field
        users_data = []
        for user in active_users:
            users_data.append({
                'id': user['id'],
                'name': user['username'],  # Map username to name
                'username': user['username'],
                'email': user['email'],
                'review_count': user['review_count']
            })
        
        serializer = ActiveUserSerializer(users_data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Get most active reviewer",
        description="Returns the user with the maximum number of reviews. "
                    "Returns user name (username) and review count.",
        responses={
            200: MostActiveReviewerSerializer,
            404: "No active reviewers found"
        }
    )
    @action(detail=False, methods=['get'], url_path='most-active-reviewer')
    def most_active_reviewer(self, request):
        """
        Get the user with the maximum number of reviews.
        
        Returns:
            Response with most active reviewer information
        """
        reviewer = get_most_active_reviewer()
        
        if not reviewer:
            return Response(
                {"error": "No active reviewers found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        data = {
            'id': reviewer.id,
            'name': reviewer.username,  # Map username to name
            'username': reviewer.username,
            'email': reviewer.email,
            'review_count': reviewer.review_count
        }
        
        serializer = MostActiveReviewerSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
