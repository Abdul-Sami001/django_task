"""
Authentication views for user registration and login.

This module provides endpoints for user registration, login, and profile management
using JWT (JSON Web Token) authentication.
"""
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema

from django.contrib.auth.models import User
from .serializers import UserRegistrationSerializer, UserSerializer


class UserRegistrationView(generics.CreateAPIView):
    """
    User registration endpoint.
    
    Creates a new user account and returns JWT tokens for immediate authentication.
    """
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    @extend_schema(
        summary="Register a new user",
        description="Creates a new user account and returns JWT access and refresh tokens. "
                    "The user can immediately use the access token to authenticate API requests.",
        request=UserRegistrationSerializer,
        responses={
            201: {
                'description': 'User created successfully',
                'content': {
                    'application/json': {
                        'example': {
                            'user': {
                                'id': 1,
                                'name': 'john_doe',
                                'username': 'john_doe',
                                'email': 'john@example.com',
                                'date_joined': '2024-01-15T10:00:00Z'
                            },
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                        }
                    }
                }
            },
            400: 'Bad Request - Validation errors (e.g., passwords don\'t match, username/email already exists)'
        }
    )
    def post(self, request, *args, **kwargs):
        """
        Register a new user and return JWT tokens.
        
        Returns:
            Response with user data and JWT tokens (access and refresh)
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens for the new user
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom login endpoint that returns user info along with JWT tokens.
    
    Extends the default TokenObtainPairView to include user information
    in the response for better API usability.
    """
    @extend_schema(
        summary="Login",
        description="Authenticate user with username and password, returns JWT access and refresh tokens "
                    "along with user information.",
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'username': {'type': 'string', 'example': 'john_doe'},
                    'password': {'type': 'string', 'format': 'password', 'example': 'password123'}
                },
                'required': ['username', 'password']
            }
        },
        responses={
            200: {
                'description': 'Login successful',
                'content': {
                    'application/json': {
                        'example': {
                            'user': {
                                'id': 1,
                                'name': 'john_doe',
                                'username': 'john_doe',
                                'email': 'john@example.com',
                                'date_joined': '2024-01-15T10:00:00Z'
                            },
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                        }
                    }
                }
            },
            401: {
                'description': 'Invalid credentials',
                'content': {
                    'application/json': {
                        'example': {
                            'detail': 'No active account found with the given credentials'
                        }
                    }
                }
            }
        }
    )
    def post(self, request, *args, **kwargs):
        """
        Login user and return JWT tokens with user info.
        
        Returns:
            Response with user data and JWT tokens (access and refresh)
        """
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            # Get user from validated credentials
            username = request.data.get('username')
            try:
                user = User.objects.get(username=username)
                # Add user info to response
                response.data['user'] = UserSerializer(user).data
            except User.DoesNotExist:
                pass  # User not found, but token generation already failed
        
        return response


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get or update current user's profile.
    
    Requires authentication. Users can only view and update their own profile.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """
        Return the current authenticated user.
        
        Returns:
            User instance of the currently authenticated user
        """
        return self.request.user

    @extend_schema(
        summary="Get current user profile",
        description="Returns the profile of the currently authenticated user. "
                    "Requires JWT authentication.",
        responses={200: UserSerializer}
    )
    def get(self, request, *args, **kwargs):
        """Get current user profile."""
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Update current user profile",
        description="Updates the profile of the currently authenticated user. "
                    "Requires JWT authentication. Can update email and username.",
        request=UserSerializer,
        responses={200: UserSerializer}
    )
    def put(self, request, *args, **kwargs):
        """Update current user profile (full update)."""
        return super().put(request, *args, **kwargs)

    @extend_schema(
        summary="Partially update current user profile",
        description="Partially updates the profile of the currently authenticated user. "
                    "Requires JWT authentication.",
        request=UserSerializer,
        responses={200: UserSerializer}
    )
    def patch(self, request, *args, **kwargs):
        """Partially update current user profile."""
        return super().patch(request, *args, **kwargs)
