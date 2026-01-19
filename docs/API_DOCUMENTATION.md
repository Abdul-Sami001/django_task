# API Documentation

Complete API documentation for the Book Review Platform REST API.

## Base URL

All API endpoints are prefixed with `/api/`:

```
http://127.0.0.1:8000/api/
```

## Authentication

Currently, the API uses `IsAuthenticatedOrReadOnly` permission:
- **Read operations** (GET): No authentication required
- **Write operations** (POST, PUT, DELETE): Authentication required

For write operations, you can authenticate using:
- Session authentication (via Django admin login)
- Token authentication (if configured)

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

**Description**: Returns the top 3 books with the highest average rating, including average rating and review count.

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

**Description**: Creates a new review for a book. Each user can only review a book once.

**Authentication**: Required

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

**Description**: Returns a paginated list of reviews. Can be filtered by book_id.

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

## Interactive Documentation

The API includes interactive Swagger documentation:

- **Swagger UI**: `http://127.0.0.1:8000/api/docs/`
- **ReDoc**: `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema**: `http://127.0.0.1:8000/api/schema/`

## Example cURL Requests

### Create a Book
```bash
curl -X POST http://127.0.0.1:8000/api/books/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "1984",
    "author": "George Orwell",
    "published_date": "1949-06-08",
    "isbn": "9780451524935"
  }'
```

### Create a Review
```bash
curl -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "book": 1,
    "rating": 5,
    "review_text": "Excellent book!"
  }'
```

### Get Top-Rated Books
```bash
curl http://127.0.0.1:8000/api/books/top-rated/
```

### List Reviews for a Book
```bash
curl http://127.0.0.1:8000/api/reviews/?book_id=1
```

## Rate Limiting

Currently, there is no rate limiting implemented. For production, consider implementing rate limiting to prevent abuse.

## CORS

CORS is configured to allow requests from:
- `http://localhost:3000`
- `http://localhost:8000`

For production, update `CORS_ALLOWED_ORIGINS` in `settings.py` with your frontend domain.
