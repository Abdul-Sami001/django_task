# API Documentation

Complete API documentation for the Book Review Platform REST API.

## Base URL

All API endpoints are prefixed with `/api/`:

### Production (Live)
```
https://abdulsami001.pythonanywhere.com/api/
```

### Local Development
```
http://127.0.0.1:8000/api/
```

**Note**: The production API is live and ready to use. All examples below work with both production and local URLs.

---

## Authentication

The API uses **JWT (JSON Web Token)** authentication for secure API access. The platform uses `IsAuthenticatedOrReadOnly` permission:

- **Read operations** (GET): No authentication required
- **Write operations** (POST, PUT, DELETE): Authentication required

### Authentication Endpoints

#### 1. Register User

**Endpoint**: `POST /api/auth/register/`

**Description**: Creates a new user account and returns JWT tokens.

**Authentication**: Not required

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

**Error Response** (400 Bad Request):
```json
{
  "password": ["Passwords don't match."],
  "username": ["A user with that username already exists."]
}
```

#### 2. Login

**Endpoint**: `POST /api/auth/login/`

**Description**: Authenticates a user and returns JWT tokens.

**Authentication**: Not required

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

**Error Response** (401 Unauthorized):
```json
{
  "detail": "No active account found with the given credentials"
}
```

#### 3. Refresh Token

**Endpoint**: `POST /api/auth/refresh/`

**Description**: Refreshes an expired access token using a refresh token.

**Authentication**: Not required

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

#### 4. Get User Profile

**Endpoint**: `GET /api/auth/profile/`

**Description**: Returns the authenticated user's profile information.

**Authentication**: Required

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

#### 5. Update User Profile

**Endpoint**: `PUT /api/auth/profile/` or `PATCH /api/auth/profile/`

**Description**: Updates the authenticated user's profile information.

**Authentication**: Required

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

**Response** (200 OK):
```json
{
  "id": 1,
  "name": "john_doe",
  "username": "john_doe",
  "email": "newemail@example.com",
  "date_joined": "2024-01-15T10:00:00Z"
}
```

### Using JWT Tokens

#### Making Authenticated Requests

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

#### Token Lifetime

- **Access Token**: Valid for 1 hour
- **Refresh Token**: Valid for 7 days

When the access token expires, use the refresh token to get a new access token via `/api/auth/refresh/`.

#### Security Features

1. **Password Validation**: Django's built-in password validators ensure strong passwords
2. **Token Rotation**: Refresh tokens are rotated on each use
3. **Token Blacklisting**: Used refresh tokens are blacklisted
4. **HTTPS**: In production, HTTPS is used to protect tokens in transit

---

## Response Format

All responses are in JSON format.

### Success Response
```json
{
  "field1": "value1",
  "field2": "value2"
}
```

### Error Response
```json
{
  "error": "Error message",
  "field_name": ["Error detail"]
}
```

## Pagination

List endpoints support pagination with a page size of 20 items per page.

**Query Parameters**:
- `page`: Page number (default: 1)

**Response Format**:
```json
{
  "count": 100,
  "next": "http://127.0.0.1:8000/api/books/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## Books API

### 1. List All Books

**Endpoint**: `GET /api/books/`

**Description**: Returns a paginated list of all books in the system.

**Authentication**: Not required

**Query Parameters**:
- `page` (optional): Page number for pagination

**Response**: `200 OK`
```json
{
  "count": 50,
  "next": "http://127.0.0.1:8000/api/books/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "The Great Gatsby",
      "author": "F. Scott Fitzgerald",
      "published_date": "1925-04-10",
      "isbn": "9780743273565",
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": 2,
      "title": "To Kill a Mockingbird",
      "author": "Harper Lee",
      "published_date": "1960-07-11",
      "isbn": "9780061120084",
      "created_at": "2024-01-15T11:00:00Z",
      "updated_at": "2024-01-15T11:00:00Z"
    }
  ]
}
```

---

### 2. Create a Book

**Endpoint**: `POST /api/books/`

**Description**: Creates a new book in the system.

**Authentication**: Required

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "title": "1984",
  "author": "George Orwell",
  "published_date": "1949-06-08",
  "isbn": "9780451524935"
}
```

**Response**: `201 Created`
```json
{
  "id": 3,
  "title": "1984",
  "author": "George Orwell",
  "published_date": "1949-06-08",
  "isbn": "9780451524935",
  "created_at": "2024-01-15T12:00:00Z",
  "updated_at": "2024-01-15T12:00:00Z"
}
```

**Error Response**: `400 Bad Request`
```json
{
  "isbn": ["Book with this isbn already exists."]
}
```

---

### 3. Retrieve a Book

**Endpoint**: `GET /api/books/{id}/`

**Description**: Returns details of a specific book.

**Authentication**: Not required

**Response**: `200 OK`
```json
{
  "id": 1,
  "title": "The Great Gatsby",
  "author": "F. Scott Fitzgerald",
  "published_date": "1925-04-10",
  "isbn": "9780743273565",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

**Error Response**: `404 Not Found`
```json
{
  "detail": "Not found."
}
```

---

### 4. Get Top-Rated Books

**Endpoint**: `GET /api/books/top-rated/`

**Description**: Returns the top 3 books with the highest average rating, including average rating and review count. This endpoint implements ORM query #1 from the requirements.

**Authentication**: Not required

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "published_date": "1925-04-10",
    "isbn": "9780743273565",
    "average_rating": "4.75",
    "review_count": 20
  },
  {
    "id": 2,
    "title": "To Kill a Mockingbird",
    "author": "Harper Lee",
    "published_date": "1960-07-11",
    "isbn": "9780061120084",
    "average_rating": "4.50",
    "review_count": 15
  },
  {
    "id": 3,
    "title": "1984",
    "author": "George Orwell",
    "published_date": "1949-06-08",
    "isbn": "9780451524935",
    "average_rating": "4.25",
    "review_count": 25
  }
]
```

---

## Reviews API

### 5. Create a Review

**Endpoint**: `POST /api/reviews/`

**Description**: Creates a new review for a book. Each user can only review a book once (enforced at database, serializer, and view levels).

**Authentication**: Required

**Headers**:
```
Authorization: Bearer <access_token>
```

**Request Body**:
```json
{
  "book": 1,
  "rating": 5,
  "review_text": "An excellent book with great character development!"
}
```

**Response**: `201 Created`
```json
{
  "id": 1,
  "user": {
    "id": 1,
    "name": "john_doe",
    "email": "john@example.com"
  },
  "book": 1,
  "book_title": "The Great Gatsby",
  "rating": 5,
  "review_text": "An excellent book with great character development!",
  "created_at": "2024-01-15T13:00:00Z",
  "updated_at": "2024-01-15T13:00:00Z"
}
```

**Error Responses**:

**400 Bad Request - Already Reviewed**:
```json
{
  "error": "You have already reviewed this book. Each user can only review a book once."
}
```

**400 Bad Request - Validation Error**:
```json
{
  "rating": ["Rating must be between 1 and 5."]
}
```

---

### 6. List Reviews

**Endpoint**: `GET /api/reviews/`

**Description**: Returns a paginated list of reviews. Can be filtered by book_id. When filtered by book_id, reviews are sorted by highest rating first, then by most recent. This implements ORM query #4 from the requirements.

**Authentication**: Not required

**Query Parameters**:
- `book_id` (optional): Filter reviews by book ID
- `page` (optional): Page number for pagination

**Example**: `GET /api/reviews/?book_id=1`

**Response**: `200 OK`
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "user": {
        "id": 1,
        "name": "john_doe",
        "email": "john@example.com"
      },
      "book": 1,
      "book_title": "The Great Gatsby",
      "rating": 5,
      "review_text": "An excellent book!",
      "created_at": "2024-01-15T13:00:00Z",
      "updated_at": "2024-01-15T13:00:00Z"
    },
    {
      "id": 2,
      "user": {
        "id": 2,
        "name": "jane_smith",
        "email": "jane@example.com"
      },
      "book": 1,
      "book_title": "The Great Gatsby",
      "rating": 4,
      "review_text": "Good read, but slow at times.",
      "created_at": "2024-01-15T14:00:00Z",
      "updated_at": "2024-01-15T14:00:00Z"
    }
  ]
}
```

**Note**: When `book_id` is provided, reviews are sorted by highest rating first, then by most recent.

---

### 7. Retrieve a Review

**Endpoint**: `GET /api/reviews/{id}/`

**Description**: Returns details of a specific review.

**Authentication**: Not required

**Response**: `200 OK`
```json
{
  "id": 1,
  "user": {
    "id": 1,
    "name": "john_doe",
    "email": "john@example.com"
  },
  "book": 1,
  "book_title": "The Great Gatsby",
  "rating": 5,
  "review_text": "An excellent book with great character development!",
  "created_at": "2024-01-15T13:00:00Z",
  "updated_at": "2024-01-15T13:00:00Z"
}
```

---

## Analytics API

### 8. Get Users with More Than N Reviews

**Endpoint**: `GET /api/analytics/active-users/`

**Description**: Returns all users who have reviewed more than the specified number of books. This implements ORM query #2 from the requirements. Default minimum is 5 reviews.

**Authentication**: Not required

**Query Parameters**:
- `min_reviews` (optional): Minimum number of reviews required (default: 5)

**Example**: `GET /api/analytics/active-users/?min_reviews=5`

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "name": "john_doe",
    "username": "john_doe",
    "email": "john@example.com",
    "review_count": 15
  },
  {
    "id": 2,
    "name": "jane_smith",
    "username": "jane_smith",
    "email": "jane@example.com",
    "review_count": 8
  }
]
```

---

### 9. Get Most Active Reviewer

**Endpoint**: `GET /api/analytics/most-active-reviewer/`

**Description**: Returns the user with the maximum number of reviews. This implements ORM query #3 from the requirements.

**Authentication**: Not required

**Response**: `200 OK`
```json
{
  "id": 1,
  "name": "john_doe",
  "username": "john_doe",
  "email": "john@example.com",
  "review_count": 15
}
```

**Error Response**: `404 Not Found`
```json
{
  "error": "No active reviewers found"
}
```

---

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 400 | Bad Request - Validation error or invalid data |
| 401 | Unauthorized - Authentication required |
| 404 | Not Found - Resource does not exist |
| 500 | Internal Server Error - Server error |

## Data Models

### Book
```json
{
  "id": "integer (read-only)",
  "title": "string (required, max 200 chars)",
  "author": "string (required, max 100 chars)",
  "published_date": "date (required, YYYY-MM-DD)",
  "isbn": "string (required, unique, 10-13 chars)",
  "created_at": "datetime (read-only)",
  "updated_at": "datetime (read-only)"
}
```

### Review
```json
{
  "id": "integer (read-only)",
  "user": {
    "id": "integer",
    "name": "string (username)",
    "email": "string"
  },
  "book": "integer (book ID)",
  "book_title": "string (read-only)",
  "rating": "integer (required, 1-5)",
  "review_text": "string (optional)",
  "created_at": "datetime (read-only)",
  "updated_at": "datetime (read-only)"
}
```

### User
```json
{
  "id": "integer (read-only)",
  "name": "string (username)",
  "username": "string (unique)",
  "email": "string",
  "date_joined": "datetime (read-only)"
}
```

---

## Interactive Documentation

The API includes interactive Swagger documentation:

### Production (Live)
- **Swagger UI**: [https://abdulsami001.pythonanywhere.com/api/docs/](https://abdulsami001.pythonanywhere.com/api/docs/)
- **ReDoc**: [https://abdulsami001.pythonanywhere.com/api/redoc/](https://abdulsami001.pythonanywhere.com/api/redoc/)
- **OpenAPI Schema**: [https://abdulsami001.pythonanywhere.com/api/schema/](https://abdulsami001.pythonanywhere.com/api/schema/)

### Local Development
- **Swagger UI**: `http://127.0.0.1:8000/api/docs/`
- **ReDoc**: `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema**: `http://127.0.0.1:8000/api/schema/`

**Try it now**: Visit the [live Swagger UI](https://abdulsami001.pythonanywhere.com/api/docs/) to explore and test all API endpoints interactively!

---

## Example cURL Requests

**Base URL**: Replace `http://127.0.0.1:8000` with `https://abdulsami001.pythonanywhere.com` for production API.

### Register User
```bash
curl -X POST https://abdulsami001.pythonanywhere.com/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "john_doe",
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123",
    "password2": "securepassword123"
  }'
```

### Login
```bash
curl -X POST https://abdulsami001.pythonanywhere.com/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "securepassword123"
  }'
```

### Create a Book
```bash
curl -X POST https://abdulsami001.pythonanywhere.com/api/books/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "title": "1984",
    "author": "George Orwell",
    "published_date": "1949-06-08",
    "isbn": "9780451524935"
  }'
```

### Create a Review
```bash
curl -X POST https://abdulsami001.pythonanywhere.com/api/reviews/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "book": 1,
    "rating": 5,
    "review_text": "Excellent book!"
  }'
```

### Get Top-Rated Books
```bash
curl https://abdulsami001.pythonanywhere.com/api/books/top-rated/
```

### List Reviews for a Book
```bash
curl https://abdulsami001.pythonanywhere.com/api/reviews/?book_id=1
```

### Get Active Users
```bash
curl https://abdulsami001.pythonanywhere.com/api/analytics/active-users/?min_reviews=5
```

### Get Most Active Reviewer
```bash
curl https://abdulsami001.pythonanywhere.com/api/analytics/most-active-reviewer/
```

---

## Rate Limiting

Currently, there is no rate limiting implemented. For production, consider implementing rate limiting to prevent abuse.

## CORS

CORS is configured to allow requests from:
- Development: `http://localhost:3000`, `http://localhost:8000`
- Production: `https://abdulsami001.pythonanywhere.com`

For production, CORS settings are automatically configured in `settings.py` based on the deployment environment.

---

## API Endpoints Summary

### Authentication
- `POST /api/auth/register/` - Register a new user
- `POST /api/auth/login/` - Login and get JWT tokens
- `POST /api/auth/refresh/` - Refresh access token
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/` - Update user profile
- `PATCH /api/auth/profile/` - Partially update user profile

### Books
- `GET /api/books/` - List all books (paginated)
- `POST /api/books/` - Create a new book (authenticated)
- `GET /api/books/{id}/` - Retrieve a specific book
- `GET /api/books/top-rated/` - Get top 3 highest-rated books

### Reviews
- `GET /api/reviews/` - List all reviews (paginated, filterable by book_id)
- `POST /api/reviews/` - Create a new review (authenticated)
- `GET /api/reviews/{id}/` - Retrieve a specific review

### Analytics
- `GET /api/analytics/active-users/` - Get users with more than N reviews
- `GET /api/analytics/most-active-reviewer/` - Get most active reviewer

---

## Requirements Implementation

This API implements all requirements from the task:

### Database Design ✅
- User, Book, and Review entities with all required fields
- Constraints: One review per user per book (enforced at multiple levels)

### ORM Queries ✅
1. **Top 3 books with highest average rating**: `GET /api/books/top-rated/`
2. **Users who reviewed more than 5 books**: `GET /api/analytics/active-users/?min_reviews=5`
3. **Most active reviewer**: `GET /api/analytics/most-active-reviewer/`
4. **Reviews for a book sorted by highest rating**: `GET /api/reviews/?book_id={id}`

### REST APIs ✅
1. **Books**: Create (`POST /api/books/`), List (`GET /api/books/`), Retrieve (`GET /api/books/{id}/`)
2. **Reviews**:
   - Add review (`POST /api/reviews/`) - Only once per user per book
   - List reviews for a book (`GET /api/reviews/?book_id={id}`) - Paginated, highest rating first
   - Top 3 highest-rated books (`GET /api/books/top-rated/`)

### Additional Features ✅
- JWT Authentication with registration, login, token refresh
- User profile management
- Swagger/OpenAPI documentation
- Pagination for list endpoints
- Comprehensive error handling
