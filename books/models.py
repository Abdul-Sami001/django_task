"""
Models for the Book Review Platform.

This module contains the Book and Review models that represent
the core entities of the application.
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Book(models.Model):
    """
    Model representing a book in the system.
    
    Attributes:
        id: Auto-generated primary key
        title: Title of the book
        author: Author of the book
        published_date: Date when the book was published
        isbn: International Standard Book Number (unique)
        created_at: Timestamp when the book record was created
        updated_at: Timestamp when the book record was last updated
    """
    title = models.CharField(
        max_length=200,
        help_text="Title of the book"
    )
    author = models.CharField(
        max_length=100,
        help_text="Author of the book"
    )
    published_date = models.DateField(
        help_text="Date when the book was published"
    )
    isbn = models.CharField(
        max_length=13,
        unique=True,
        help_text="International Standard Book Number (unique identifier)"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the book record was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the book record was last updated"
    )

    class Meta:
        """Meta options for the Book model."""
        ordering = ['-created_at']
        verbose_name = "Book"
        verbose_name_plural = "Books"
        indexes = [
            models.Index(fields=['title']),
            models.Index(fields=['author']),
            models.Index(fields=['isbn']),
        ]

    def __str__(self) -> str:
        """Return string representation of the book."""
        return f"{self.title} by {self.author}"


class Review(models.Model):
    """
    Model representing a review for a book.
    
    Attributes:
        id: Auto-generated primary key
        user: Foreign key to User who wrote the review
        book: Foreign key to Book being reviewed
        rating: Rating from 1 to 5
        review_text: Text content of the review
        created_at: Timestamp when the review was created
        updated_at: Timestamp when the review was last updated
    
    Constraints:
        - Unique constraint on (user, book) ensures a user can only review a book once
        - Rating must be between 1 and 5
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text="User who wrote the review"
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text="Book being reviewed"
    )
    rating = models.IntegerField(
        validators=[
            MinValueValidator(1, message="Rating must be at least 1"),
            MaxValueValidator(5, message="Rating must be at most 5")
        ],
        help_text="Rating from 1 to 5"
    )
    review_text = models.TextField(
        blank=True,
        null=True,
        help_text="Text content of the review"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the review was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the review was last updated"
    )

    class Meta:
        """Meta options for the Review model."""
        ordering = ['-rating', '-created_at']
        verbose_name = "Review"
        verbose_name_plural = "Reviews"
        # Unique constraint: A user can only review a book once
        unique_together = [['user', 'book']]
        indexes = [
            models.Index(fields=['book', '-rating']),
            models.Index(fields=['user']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self) -> str:
        """Return string representation of the review."""
        return f"Review by {self.user.username} for {self.book.title} - Rating: {self.rating}"
