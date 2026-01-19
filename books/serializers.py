"""
Serializers for the Book Review Platform API.

This module contains all serializers used for converting model instances
to JSON and vice versa for the REST API.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Book, Review


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    
    Maps username to 'name' field in API responses to match requirements.
    Includes email field as required.
    """
    name = serializers.CharField(source='username', read_only=True)

    class Meta:
        """Meta options for UserSerializer."""
        model = User
        fields = ['id', 'name', 'username', 'email', 'date_joined']
        read_only_fields = ['id', 'name', 'date_joined']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    
    Handles user creation with password validation and confirmation.
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        help_text="User password"
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        label="Confirm Password",
        help_text="Confirm password"
    )
    email = serializers.EmailField(required=True)
    name = serializers.CharField(source='username', required=True, help_text="Username (displayed as name)")

    class Meta:
        """Meta options for UserRegistrationSerializer."""
        model = User
        fields = ('id', 'name', 'username', 'email', 'password', 'password2')
        extra_kwargs = {
            'username': {'required': True},
        }

    def validate(self, attrs):
        """
        Validate that passwords match.
        
        Args:
            attrs: Dictionary of validated field values
            
        Returns:
            Validated attributes
            
        Raises:
            serializers.ValidationError: If passwords don't match
        """
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        return attrs

    def create(self, validated_data):
        """
        Create and return a new user with hashed password.
        
        Args:
            validated_data: Validated user data
            
        Returns:
            Created User instance
        """
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class BookSerializer(serializers.ModelSerializer):
    """
    Serializer for Book model.
    
    Used for creating, listing, and retrieving books.
    """
    class Meta:
        """Meta options for BookSerializer."""
        model = Book
        fields = ['id', 'title', 'author', 'published_date', 'isbn', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_isbn(self, value: str) -> str:
        """
        Validate ISBN format.
        
        Args:
            value: ISBN string to validate
            
        Returns:
            Validated ISBN string
            
        Raises:
            serializers.ValidationError: If ISBN format is invalid
        """
        # Basic validation: ISBN should be 10 or 13 characters
        if len(value) not in [10, 13]:
            raise serializers.ValidationError("ISBN must be 10 or 13 characters long.")
        # Check if ISBN contains only digits or hyphens
        if not value.replace('-', '').isdigit():
            raise serializers.ValidationError("ISBN must contain only digits and hyphens.")
        return value


class ReviewSerializer(serializers.ModelSerializer):
    """
    Serializer for Review model.
    
    Includes nested user information with username as 'name' and email.
    """
    user = UserSerializer(read_only=True)
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all(), write_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        """Meta options for ReviewSerializer."""
        model = Review
        fields = [
            'id', 'user', 'book', 'book_title', 'rating', 'review_text',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'book_title']

    def validate_rating(self, value: int) -> int:
        """
        Validate rating is between 1 and 5.
        
        Args:
            value: Rating value to validate
            
        Returns:
            Validated rating value
            
        Raises:
            serializers.ValidationError: If rating is not between 1 and 5
        """
        if not (1 <= value <= 5):
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def create(self, validated_data):
        """
        Create a new review.
        
        Automatically sets the user to the current request user.
        Ensures one review per user per book constraint.
        
        Args:
            validated_data: Validated review data
            
        Returns:
            Created Review instance
            
        Raises:
            serializers.ValidationError: If user has already reviewed this book
        """
        user = self.context['request'].user
        book = validated_data['book']
        
        # Check if user has already reviewed this book
        if Review.objects.filter(user=user, book=book).exists():
            raise serializers.ValidationError(
                {"book": "You have already reviewed this book. Each user can only review a book once."}
            )
        
        validated_data['user'] = user
        return super().create(validated_data)


class TopRatedBookSerializer(serializers.Serializer):
    """
    Serializer for top-rated books with aggregated data.
    
    Used for the top-rated books endpoint that returns books with
    average rating and review count.
    """
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField(read_only=True)
    author = serializers.CharField(read_only=True)
    published_date = serializers.DateField(read_only=True)
    isbn = serializers.CharField(read_only=True)
    average_rating = serializers.DecimalField(max_digits=3, decimal_places=2, read_only=True)
    review_count = serializers.IntegerField(read_only=True)


class ActiveUserSerializer(serializers.Serializer):
    """
    Serializer for users with more than N reviews.
    
    Used for the active users endpoint that returns users who have
    reviewed more than a specified number of books.
    """
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    review_count = serializers.IntegerField(read_only=True)


class MostActiveReviewerSerializer(serializers.Serializer):
    """
    Serializer for the most active reviewer.
    
    Used for the most active reviewer endpoint that returns the user
    with the maximum number of reviews.
    """
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    review_count = serializers.IntegerField(read_only=True)
