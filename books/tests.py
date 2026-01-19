"""
Comprehensive test suite for the Book Review Platform.

This module contains tests for:
- Models (Book, Review)
- API Views (Books, Reviews, Analytics, Authentication)
- Serializers
- ORM Queries
- Permissions and Constraints
"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.db import IntegrityError
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import date, timedelta

from .models import Book, Review
from .queries import (
    get_top_rated_books,
    get_users_with_more_than_n_reviews,
    get_most_active_reviewer,
    get_book_reviews_with_reviewer_info,
    get_book_statistics
)


# ==================== Model Tests ====================

class BookModelTest(TestCase):
    """Test cases for the Book model."""
    
    def setUp(self):
        """Set up test data."""
        self.book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            published_date=date(1925, 4, 10),
            isbn="9780743273565"
        )
    
    def test_book_creation(self):
        """Test creating a book."""
        self.assertEqual(self.book.title, "The Great Gatsby")
        self.assertEqual(self.book.author, "F. Scott Fitzgerald")
        self.assertEqual(self.book.isbn, "9780743273565")
        self.assertIsNotNone(self.book.created_at)
        self.assertIsNotNone(self.book.updated_at)
    
    def test_book_str_representation(self):
        """Test book string representation."""
        expected = "The Great Gatsby by F. Scott Fitzgerald"
        self.assertEqual(str(self.book), expected)
    
    def test_book_isbn_uniqueness(self):
        """Test that ISBN must be unique."""
        with self.assertRaises(IntegrityError):
            Book.objects.create(
                title="Another Book",
                author="Another Author",
                published_date=date(2000, 1, 1),
                isbn="9780743273565"  # Same ISBN
            )
    
    def test_book_ordering(self):
        """Test that books are ordered by created_at descending."""
        book2 = Book.objects.create(
            title="1984",
            author="George Orwell",
            published_date=date(1949, 6, 8),
            isbn="9780451524935"
        )
        books = list(Book.objects.all())
        # book2 should come first (more recent)
        self.assertEqual(books[0], book2)
        self.assertEqual(books[1], self.book)


class ReviewModelTest(TestCase):
    """Test cases for the Review model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            published_date=date(1925, 4, 10),
            isbn="9780743273565"
        )
        self.review = Review.objects.create(
            user=self.user,
            book=self.book,
            rating=5,
            review_text="Excellent book!"
        )
    
    def test_review_creation(self):
        """Test creating a review."""
        self.assertEqual(self.review.user, self.user)
        self.assertEqual(self.review.book, self.book)
        self.assertEqual(self.review.rating, 5)
        self.assertEqual(self.review.review_text, "Excellent book!")
        self.assertIsNotNone(self.review.created_at)
        self.assertIsNotNone(self.review.updated_at)
    
    def test_review_str_representation(self):
        """Test review string representation."""
        expected = f"Review by {self.user.username} for {self.book.title} - Rating: 5"
        self.assertEqual(str(self.review), expected)
    
    def test_one_review_per_user_per_book_constraint(self):
        """Test that a user can only review a book once."""
        with self.assertRaises(IntegrityError):
            Review.objects.create(
                user=self.user,
                book=self.book,
                rating=4,
                review_text="Another review"
            )
    
    def test_user_can_review_different_books(self):
        """Test that a user can review multiple different books."""
        book2 = Book.objects.create(
            title="1984",
            author="George Orwell",
            published_date=date(1949, 6, 8),
            isbn="9780451524935"
        )
        review2 = Review.objects.create(
            user=self.user,
            book=book2,
            rating=4,
            review_text="Good book"
        )
        self.assertIsNotNone(review2)
        self.assertEqual(Review.objects.filter(user=self.user).count(), 2)
    
    def test_rating_validation(self):
        """Test rating must be between 1 and 5."""
        from django.core.exceptions import ValidationError
        from django.db import transaction
        
        # Test rating = 0 (should fail)
        with self.assertRaises(Exception):  # Could be ValidationError or IntegrityError
            with transaction.atomic():
                Review.objects.create(
                    user=self.user,
                    book=self.book,
                    rating=0
                )
        
        # Test rating = 6 (should fail)
        with self.assertRaises(Exception):
            with transaction.atomic():
                Review.objects.create(
                    user=self.user,
                    book=self.book,
                    rating=6
                )
    
    def test_review_ordering(self):
        """Test that reviews are ordered by rating descending, then created_at descending."""
        user2 = User.objects.create_user(
            username="jane_smith",
            email="jane@example.com",
            password="testpass123"
        )
        review2 = Review.objects.create(
            user=user2,
            book=self.book,
            rating=3,
            review_text="Average book"
        )
        reviews = list(Review.objects.filter(book=self.book))
        # Higher rating should come first
        self.assertEqual(reviews[0], self.review)
        self.assertEqual(reviews[1], review2)


# ==================== Authentication Tests ====================

class AuthenticationAPITest(TestCase):
    """Test cases for authentication endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.register_url = reverse('books:register')
        self.login_url = reverse('books:login')
        self.refresh_url = reverse('books:token_refresh')
        self.profile_url = reverse('books:user_profile')
    
    def test_user_registration_success(self):
        """Test successful user registration."""
        data = {
            "name": "john_doe",
            "username": "john_doe",
            "email": "john@example.com",
            "password": "securepass123",
            "password2": "securepass123"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['username'], 'john_doe')
    
    def test_user_registration_password_mismatch(self):
        """Test registration with mismatched passwords."""
        data = {
            "name": "john_doe",
            "username": "john_doe",
            "email": "john@example.com",
            "password": "securepass123",
            "password2": "differentpass"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_registration_duplicate_username(self):
        """Test registration with duplicate username."""
        User.objects.create_user(
            username="john_doe",
            email="existing@example.com",
            password="testpass123"
        )
        data = {
            "name": "john_doe",
            "username": "john_doe",
            "email": "john@example.com",
            "password": "securepass123",
            "password2": "securepass123"
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_login_success(self):
        """Test successful user login."""
        user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        data = {
            "username": "john_doe",
            "password": "testpass123"
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('user', response.data)
    
    def test_user_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        data = {
            "username": "john_doe",
            "password": "wrongpassword"
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_token_refresh(self):
        """Test token refresh."""
        user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        refresh = RefreshToken.for_user(user)
        data = {
            "refresh": str(refresh)
        }
        response = self.client.post(self.refresh_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
    
    def test_get_user_profile_authenticated(self):
        """Test getting user profile when authenticated."""
        user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.client.force_authenticate(user=user)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'john_doe')
    
    def test_get_user_profile_unauthenticated(self):
        """Test getting user profile when not authenticated."""
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_update_user_profile(self):
        """Test updating user profile."""
        user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.client.force_authenticate(user=user)
        data = {
            "email": "newemail@example.com"
        }
        response = self.client.patch(self.profile_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.email, "newemail@example.com")


# ==================== Books API Tests ====================

class BooksAPITest(TestCase):
    """Test cases for Books API endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            published_date=date(1925, 4, 10),
            isbn="9780743273565"
        )
    
    def test_list_books_unauthenticated(self):
        """Test listing books without authentication."""
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
    
    def test_create_book_authenticated(self):
        """Test creating a book when authenticated."""
        self.client.force_authenticate(user=self.user)
        data = {
            "title": "1984",
            "author": "George Orwell",
            "published_date": "1949-06-08",
            "isbn": "9780451524935"
        }
        response = self.client.post('/api/books/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], '1984')
    
    def test_create_book_unauthenticated(self):
        """Test creating a book without authentication."""
        data = {
            "title": "1984",
            "author": "George Orwell",
            "published_date": "1949-06-08",
            "isbn": "9780451524935"
        }
        response = self.client.post('/api/books/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_create_book_duplicate_isbn(self):
        """Test creating a book with duplicate ISBN."""
        self.client.force_authenticate(user=self.user)
        data = {
            "title": "Another Book",
            "author": "Another Author",
            "published_date": "2000-01-01",
            "isbn": "9780743273565"  # Same as existing book
        }
        response = self.client.post('/api/books/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_retrieve_book(self):
        """Test retrieving a specific book."""
        response = self.client.get(f'/api/books/{self.book.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'The Great Gatsby')
    
    def test_retrieve_nonexistent_book(self):
        """Test retrieving a book that doesn't exist."""
        response = self.client.get('/api/books/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_top_rated_books(self):
        """Test getting top-rated books."""
        # Create more books with reviews
        book2 = Book.objects.create(
            title="1984",
            author="George Orwell",
            published_date=date(1949, 6, 8),
            isbn="9780451524935"
        )
        book3 = Book.objects.create(
            title="To Kill a Mockingbird",
            author="Harper Lee",
            published_date=date(1960, 7, 11),
            isbn="9780061120084"
        )
        
        # Create reviews with different ratings
        Review.objects.create(user=self.user, book=self.book, rating=5)
        Review.objects.create(user=self.user, book=book2, rating=4)
        Review.objects.create(user=self.user, book=book3, rating=3)
        
        response = self.client.get('/api/books/top-rated/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
        # First book should have highest rating
        self.assertEqual(response.data[0]['id'], self.book.id)
        self.assertEqual(float(response.data[0]['average_rating']), 5.0)
    
    def test_top_rated_books_no_reviews(self):
        """Test top-rated books when no reviews exist."""
        response = self.client.get('/api/books/top-rated/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)


# ==================== Reviews API Tests ====================

class ReviewsAPITest(TestCase):
    """Test cases for Reviews API endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.user2 = User.objects.create_user(
            username="jane_smith",
            email="jane@example.com",
            password="testpass123"
        )
        self.book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            published_date=date(1925, 4, 10),
            isbn="9780743273565"
        )
        self.review = Review.objects.create(
            user=self.user,
            book=self.book,
            rating=5,
            review_text="Excellent book!"
        )
    
    def test_list_reviews(self):
        """Test listing all reviews."""
        response = self.client.get('/api/reviews/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
    
    def test_list_reviews_filtered_by_book(self):
        """Test listing reviews filtered by book_id."""
        book2 = Book.objects.create(
            title="1984",
            author="George Orwell",
            published_date=date(1949, 6, 8),
            isbn="9780451524935"
        )
        Review.objects.create(
            user=self.user2,
            book=book2,
            rating=4,
            review_text="Good book"
        )
        
        response = self.client.get(f'/api/reviews/?book_id={self.book.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should only return reviews for the specified book
        # Note: 'book' is write_only in serializer, but book_title should match
        for review in response.data['results']:
            self.assertEqual(review['book_title'], self.book.title)
    
    def test_list_reviews_sorted_by_rating(self):
        """Test that reviews are sorted by highest rating first."""
        Review.objects.create(
            user=self.user2,
            book=self.book,
            rating=3,
            review_text="Average book"
        )
        
        response = self.client.get(f'/api/reviews/?book_id={self.book.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results']
        # First review should have higher rating
        self.assertGreaterEqual(results[0]['rating'], results[1]['rating'])
    
    def test_create_review_authenticated(self):
        """Test creating a review when authenticated."""
        self.client.force_authenticate(user=self.user2)
        book2 = Book.objects.create(
            title="1984",
            author="George Orwell",
            published_date=date(1949, 6, 8),
            isbn="9780451524935"
        )
        data = {
            "book": book2.id,
            "rating": 4,
            "review_text": "Great book!"
        }
        response = self.client.post('/api/reviews/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['rating'], 4)
    
    def test_create_review_unauthenticated(self):
        """Test creating a review without authentication."""
        data = {
            "book": self.book.id,
            "rating": 4,
            "review_text": "Great book!"
        }
        response = self.client.post('/api/reviews/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_create_review_duplicate(self):
        """Test that a user cannot review the same book twice."""
        self.client.force_authenticate(user=self.user)
        data = {
            "book": self.book.id,
            "rating": 3,
            "review_text": "Another review"
        }
        response = self.client.post('/api/reviews/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_create_review_invalid_rating(self):
        """Test creating a review with invalid rating."""
        self.client.force_authenticate(user=self.user2)
        book2 = Book.objects.create(
            title="1984",
            author="George Orwell",
            published_date=date(1949, 6, 8),
            isbn="9780451524935"
        )
        data = {
            "book": book2.id,
            "rating": 6,  # Invalid rating
            "review_text": "Great book!"
        }
        response = self.client.post('/api/reviews/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_retrieve_review(self):
        """Test retrieving a specific review."""
        response = self.client.get(f'/api/reviews/{self.review.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.review.id)
        self.assertEqual(response.data['rating'], 5)
    
    def test_retrieve_nonexistent_review(self):
        """Test retrieving a review that doesn't exist."""
        response = self.client.get('/api/reviews/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


# ==================== Analytics API Tests ====================

class AnalyticsAPITest(TestCase):
    """Test cases for Analytics API endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.user2 = User.objects.create_user(
            username="jane_smith",
            email="jane@example.com",
            password="testpass123"
        )
        self.user3 = User.objects.create_user(
            username="bob_wilson",
            email="bob@example.com",
            password="testpass123"
        )
        
        # Create books
        self.books = []
        for i in range(10):
            book = Book.objects.create(
                title=f"Book {i+1}",
                author=f"Author {i+1}",
                published_date=date(2000 + i, 1, 1),
                isbn=f"978000000000{i}"
            )
            self.books.append(book)
        
        # Create reviews: user1 has 8 reviews, user2 has 6 reviews, user3 has 3 reviews
        for i in range(8):
            Review.objects.create(
                user=self.user1,
                book=self.books[i],
                rating=5,
                review_text=f"Review {i+1}"
            )
        
        for i in range(6):
            Review.objects.create(
                user=self.user2,
                book=self.books[i],
                rating=4,
                review_text=f"Review {i+1}"
            )
        
        for i in range(3):
            Review.objects.create(
                user=self.user3,
                book=self.books[i],
                rating=3,
                review_text=f"Review {i+1}"
            )
    
    def test_active_users_default(self):
        """Test getting active users with default min_reviews=5."""
        response = self.client.get('/api/analytics/active-users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # user1 and user2
        # Should be ordered by review_count descending
        self.assertEqual(response.data[0]['username'], 'john_doe')
        self.assertEqual(response.data[0]['review_count'], 8)
    
    def test_active_users_custom_min_reviews(self):
        """Test getting active users with custom min_reviews."""
        response = self.client.get('/api/analytics/active-users/?min_reviews=7')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Only user1
        self.assertEqual(response.data[0]['username'], 'john_doe')
    
    def test_active_users_no_results(self):
        """Test active users when no users meet criteria."""
        response = self.client.get('/api/analytics/active-users/?min_reviews=20')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_most_active_reviewer(self):
        """Test getting the most active reviewer."""
        response = self.client.get('/api/analytics/most-active-reviewer/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'john_doe')
        self.assertEqual(response.data['review_count'], 8)
    
    def test_most_active_reviewer_no_reviews(self):
        """Test most active reviewer when no reviews exist."""
        Review.objects.all().delete()
        response = self.client.get('/api/analytics/most-active-reviewer/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('error', response.data)


# ==================== ORM Query Tests ====================

class ORMQueryTest(TestCase):
    """Test cases for ORM query functions."""
    
    def setUp(self):
        """Set up test data."""
        self.user1 = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.user2 = User.objects.create_user(
            username="jane_smith",
            email="jane@example.com",
            password="testpass123"
        )
        
        # Create books with different ratings
        self.book1 = Book.objects.create(
            title="Book 1",
            author="Author 1",
            published_date=date(2000, 1, 1),
            isbn="9780000000001"
        )
        self.book2 = Book.objects.create(
            title="Book 2",
            author="Author 2",
            published_date=date(2001, 1, 1),
            isbn="9780000000002"
        )
        self.book3 = Book.objects.create(
            title="Book 3",
            author="Author 3",
            published_date=date(2002, 1, 1),
            isbn="9780000000003"
        )
        
        # Create reviews
        Review.objects.create(user=self.user1, book=self.book1, rating=5)
        Review.objects.create(user=self.user2, book=self.book1, rating=4)
        Review.objects.create(user=self.user1, book=self.book2, rating=3)
        Review.objects.create(user=self.user2, book=self.book3, rating=5)
    
    def test_get_top_rated_books(self):
        """Test getting top-rated books."""
        top_books = get_top_rated_books(limit=3)
        self.assertEqual(len(top_books), 3)
        # Check that all books have reviews
        for book in top_books:
            self.assertIsNotNone(book.average_rating)
            self.assertGreater(book.review_count, 0)
        # book1 should have average rating of 4.5 (5 and 4)
        book1_avg = next((b for b in top_books if b.id == self.book1.id), None)
        if book1_avg:
            self.assertEqual(float(book1_avg.average_rating), 4.5)
    
    def test_get_top_rated_books_no_reviews(self):
        """Test top-rated books when no reviews exist."""
        Review.objects.all().delete()
        top_books = get_top_rated_books(limit=3)
        self.assertEqual(len(top_books), 0)
    
    def test_get_users_with_more_than_n_reviews(self):
        """Test getting users with more than N reviews."""
        # Create more reviews for user1 and user2
        book4 = Book.objects.create(
            title="Book 4",
            author="Author 4",
            published_date=date(2003, 1, 1),
            isbn="9780000000004"
        )
        book5 = Book.objects.create(
            title="Book 5",
            author="Author 5",
            published_date=date(2004, 1, 1),
            isbn="9780000000005"
        )
        Review.objects.create(user=self.user1, book=book4, rating=5)
        Review.objects.create(user=self.user2, book=book5, rating=4)
        
        active_users = get_users_with_more_than_n_reviews(min_reviews=2)
        self.assertGreaterEqual(len(active_users), 2)
        # Should be ordered by review_count descending
        # Both users have 2 reviews, so order may vary, but both should be present
        usernames = [user['username'] for user in active_users]
        self.assertIn('john_doe', usernames)
        self.assertIn('jane_smith', usernames)
    
    def test_get_most_active_reviewer(self):
        """Test getting the most active reviewer."""
        # Create more reviews for user1
        book4 = Book.objects.create(
            title="Book 4",
            author="Author 4",
            published_date=date(2003, 1, 1),
            isbn="9780000000004"
        )
        Review.objects.create(user=self.user1, book=book4, rating=5)
        
        reviewer = get_most_active_reviewer()
        self.assertIsNotNone(reviewer)
        self.assertEqual(reviewer.username, 'john_doe')
        self.assertEqual(reviewer.review_count, 3)
    
    def test_get_most_active_reviewer_no_reviews(self):
        """Test most active reviewer when no reviews exist."""
        Review.objects.all().delete()
        reviewer = get_most_active_reviewer()
        self.assertIsNone(reviewer)
    
    def test_get_book_reviews_with_reviewer_info(self):
        """Test getting book reviews with reviewer information."""
        reviews = get_book_reviews_with_reviewer_info(self.book1.id)
        self.assertEqual(len(reviews), 2)
        # Should be sorted by rating descending
        self.assertEqual(reviews[0].rating, 5)
        self.assertEqual(reviews[1].rating, 4)
        # Should include user information
        self.assertIsNotNone(reviews[0].user)
        self.assertEqual(reviews[0].user.username, 'john_doe')
    
    def test_get_book_statistics(self):
        """Test getting book statistics."""
        stats = get_book_statistics(self.book1.id)
        self.assertIsNotNone(stats['book'])
        self.assertEqual(stats['book'].id, self.book1.id)
        self.assertEqual(float(stats['average_rating']), 4.5)
        self.assertEqual(stats['review_count'], 2)


# ==================== Serializer Tests ====================

class SerializerTest(TestCase):
    """Test cases for serializers."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.book = Book.objects.create(
            title="The Great Gatsby",
            author="F. Scott Fitzgerald",
            published_date=date(1925, 4, 10),
            isbn="9780743273565"
        )
    
    def test_book_serializer(self):
        """Test BookSerializer."""
        from .serializers import BookSerializer
        serializer = BookSerializer(self.book)
        self.assertEqual(serializer.data['title'], 'The Great Gatsby')
        self.assertEqual(serializer.data['isbn'], '9780743273565')
    
    def test_review_serializer(self):
        """Test ReviewSerializer."""
        from .serializers import ReviewSerializer
        review = Review.objects.create(
            user=self.user,
            book=self.book,
            rating=5,
            review_text="Excellent!"
        )
        serializer = ReviewSerializer(review)
        self.assertEqual(serializer.data['rating'], 5)
        self.assertIn('user', serializer.data)
        self.assertEqual(serializer.data['user']['username'], 'john_doe')
    
    def test_user_registration_serializer(self):
        """Test UserRegistrationSerializer."""
        from .serializers import UserRegistrationSerializer
        data = {
            "name": "jane_smith",
            "username": "jane_smith",
            "email": "jane@example.com",
            "password": "securepass123",
            "password2": "securepass123"
        }
        serializer = UserRegistrationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, 'jane_smith')
        self.assertTrue(user.check_password('securepass123'))


# ==================== Integration Tests ====================

class IntegrationTest(TestCase):
    """Integration tests for complete workflows."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
    
    def test_complete_workflow(self):
        """Test a complete workflow: register -> create book -> create review -> view analytics."""
        # 1. Register user
        register_data = {
            "name": "john_doe",
            "username": "john_doe",
            "email": "john@example.com",
            "password": "securepass123",
            "password2": "securepass123"
        }
        response = self.client.post('/api/auth/register/', register_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        access_token = response.data['access']
        
        # 2. Create book
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        book_data = {
            "title": "1984",
            "author": "George Orwell",
            "published_date": "1949-06-08",
            "isbn": "9780451524935"
        }
        response = self.client.post('/api/books/', book_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        book_id = response.data['id']
        
        # 3. Create review
        review_data = {
            "book": book_id,
            "rating": 5,
            "review_text": "Excellent book!"
        }
        response = self.client.post('/api/reviews/', review_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 4. Get top-rated books
        response = self.client.get('/api/books/top-rated/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], book_id)
    
    def test_pagination(self):
        """Test pagination for list endpoints."""
        # Create multiple books
        user = User.objects.create_user(
            username="john_doe",
            email="john@example.com",
            password="testpass123"
        )
        self.client.force_authenticate(user=user)
        
        for i in range(25):
            Book.objects.create(
                title=f"Book {i+1}",
                author=f"Author {i+1}",
                published_date=date(2000 + i, 1, 1),
                isbn=f"978000000000{i}"
            )
        
        # Test first page
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 20)  # Page size is 20
        self.assertIsNotNone(response.data['next'])
        
        # Test second page
        response = self.client.get('/api/books/?page=2')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 5)  # Remaining 5 books
        self.assertIsNone(response.data['next'])
