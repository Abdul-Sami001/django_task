# Authentication & Authorization Guide

## Overview

The Book Review Platform uses JWT (JSON Web Token) authentication for secure API access. Users must register and login to create books and reviews.

## Authentication Endpoints

### 1. Register User
**Endpoint**: `POST /api/auth/register/`

**Request Body**:
```json
{
  "name": "john_doe",
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123",
  "password2": "securepassword123"
}
```

**Response** (201 Created):
```json
{
  "user": {
    "id": 1,
    "name": "john_doe",
    "username": "john_doe",
    "email": "john@example.com",
    "date_joined": "2024-01-15T10:00:00Z"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "message": "User registered successfully"
}
```

### 2. Login
**Endpoint**: `POST /api/auth/login/`

**Request Body**:
```json
{
  "username": "john_doe",
  "password": "securepassword123"
}
```

**Response** (200 OK):
```json
{
  "user": {
    "id": 1,
    "name": "john_doe",
    "username": "john_doe",
    "email": "john@example.com",
    "date_joined": "2024-01-15T10:00:00Z"
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### 3. Refresh Token
**Endpoint**: `POST /api/auth/refresh/`

**Request Body**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response** (200 OK):
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### 4. Get User Profile
**Endpoint**: `GET /api/auth/profile/`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Response** (200 OK):
```json
{
  "id": 1,
  "name": "john_doe",
  "username": "john_doe",
  "email": "john@example.com",
  "date_joined": "2024-01-15T10:00:00Z"
}
```

### 5. Update User Profile
**Endpoint**: `PUT /api/auth/profile/` or `PATCH /api/auth/profile/`

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "email": "newemail@example.com"
}
```

## Using JWT Tokens

### Making Authenticated Requests

Include the access token in the Authorization header:

```bash
curl -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_access_token>" \
  -d '{
    "book": 1,
    "rating": 5,
    "review_text": "Great book!"
  }'
```

### Token Lifetime

- **Access Token**: Valid for 1 hour
- **Refresh Token**: Valid for 7 days

When the access token expires, use the refresh token to get a new access token.

## Permission Levels

- **Read Operations** (GET): Available to everyone (authenticated or not)
- **Write Operations** (POST, PUT, DELETE): Require authentication

This is controlled by `IsAuthenticatedOrReadOnly` permission class.

## Security Features

1. **Password Validation**: Django's built-in password validators ensure strong passwords
2. **Token Rotation**: Refresh tokens are rotated on each use
3. **Token Blacklisting**: Used refresh tokens are blacklisted
4. **HTTPS Recommended**: In production, always use HTTPS to protect tokens in transit
