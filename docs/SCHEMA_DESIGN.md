# Database Schema Design

## Overview

This document describes the database schema design for the Book Review Platform. The schema consists of three main entities: User, Book, and Review.

## Entity Relationship Diagram

### Text-Based ERD

```
┌─────────────┐         ┌─────────────┐
│    User     │         │    Book     │
│             │         │             │
│ - id (PK)   │         │ - id (PK)   │
│ - username  │         │ - title     │
│ - email     │         │ - author    │
│             │         │ - published │
└──────┬──────┘         │   _date     │
       │                │ - isbn      │
       │                │ - created_at│
       │                │ - updated_at│
       │                └──────┬──────┘
       │                       │
       │                       │
       └───────────┬───────────┘
                   │
            ┌──────▼──────┐
            │   Review   │
            │             │
            │ - id (PK)   │
            │ - user_id   │
            │   (FK)      │
            │ - book_id   │
            │   (FK)      │
            │ - rating    │
            │ - review_   │
            │   text      │
            │ - created_at│
            │ - updated_at│
            └─────────────┘
```

### Visual Database Diagram

A visual Entity Relationship Diagram (ERD) is available as a PNG file:
- **File**: [docs/Database-Diagram.png](Database-Diagram.png)
- **Generated using**: [dbdiagram.io](https://dbdiagram.io)
- **Shows**: All tables, relationships, foreign keys, constraints, and indexes

This diagram provides a clear visual representation of the database structure and is useful for understanding the relationships between entities at a glance.

## Tables

### 1. User Table (Django Built-in)

The User table uses Django's built-in `django.contrib.auth.models.User` model.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | Primary Key | Auto-generated unique identifier |
| username | CharField(150) | Unique, Required | Username (used as "name" in API) |
| email | EmailField | Optional | User's email address |
| password | CharField | Required | Hashed password |
| first_name | CharField(30) | Optional | User's first name |
| last_name | CharField(150) | Optional | User's last name |
| is_active | BooleanField | Default: True | Whether user account is active |
| is_staff | BooleanField | Default: False | Whether user can access admin |
| is_superuser | BooleanField | Default: False | Whether user has all permissions |
| date_joined | DateTimeField | Auto | Account creation timestamp |

**Note**: For API responses, `username` is mapped to `name` field to match requirements.

### 2. Book Table

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | Primary Key | Auto-generated unique identifier |
| title | CharField(200) | Required | Title of the book |
| author | CharField(100) | Required | Author of the book |
| published_date | DateField | Required | Date when the book was published |
| isbn | CharField(13) | Unique, Required | International Standard Book Number |
| created_at | DateTimeField | Auto | Timestamp when record was created |
| updated_at | DateTimeField | Auto | Timestamp when record was last updated |

**Indexes**:
- Index on `title` for faster title searches
- Index on `author` for faster author filtering
- Index on `isbn` for faster ISBN lookups

**Constraints**:
- `isbn` must be unique across all books
- `isbn` must be 10 or 13 characters (validated in serializer)

### 3. Review Table

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BigAutoField | Primary Key | Auto-generated unique identifier |
| user_id | ForeignKey | Required, References User | User who wrote the review |
| book_id | ForeignKey | Required, References Book | Book being reviewed |
| rating | IntegerField | Required, 1-5 | Rating from 1 to 5 |
| review_text | TextField | Optional | Text content of the review |
| created_at | DateTimeField | Auto | Timestamp when review was created |
| updated_at | DateTimeField | Auto | Timestamp when review was last updated |

**Indexes**:
- Composite index on `(book_id, -rating)` for efficient sorting by book and rating
- Index on `user_id` for faster user-based queries
- Index on `-created_at` for chronological sorting

**Constraints**:
- Unique constraint on `(user_id, book_id)` - A user can only review a book once
- `rating` must be between 1 and 5 (validated in model and serializer)
- Foreign key constraints ensure referential integrity

## Relationships

### User ↔ Review (One-to-Many)
- One user can write multiple reviews
- Each review belongs to exactly one user
- Implemented via `ForeignKey` from Review to User
- Related name: `reviews` (access via `user.reviews.all()`)

### Book ↔ Review (One-to-Many)
- One book can have multiple reviews
- Each review is for exactly one book
- Implemented via `ForeignKey` from Review to Book
- Related name: `reviews` (access via `book.reviews.all()`)

### User ↔ Book (Many-to-Many through Review)
- Users and books have a many-to-many relationship through reviews
- A user can review multiple books
- A book can be reviewed by multiple users
- The relationship is constrained: each user can only review each book once

## Design Decisions

### 1. Using Django's Built-in User Model
- **Decision**: Use `django.contrib.auth.models.User` instead of creating a custom user model
- **Rationale**: 
  - The requirements only need `id`, `name` (username), and `email`
  - Django's User model already provides these fields
  - Reduces complexity and follows Django best practices
  - Easy to extend later if needed

### 2. Unique Constraint on (user, book)
- **Decision**: Enforce one review per user per book at the database level
- **Rationale**:
  - Prevents duplicate reviews even if application logic fails
  - Database-level constraint is more reliable than application-level checks
  - Improves data integrity

### 3. Rating Validation
- **Decision**: Validate rating (1-5) at both model and serializer level
- **Rationale**:
  - Model-level validation ensures data integrity
  - Serializer-level validation provides better error messages to API consumers
  - Double validation provides defense in depth

### 4. Indexes
- **Decision**: Add indexes on frequently queried fields
- **Rationale**:
  - Improves query performance for common operations
  - Composite index on `(book_id, -rating)` optimizes the "reviews for a book sorted by rating" query
  - Indexes on `title`, `author`, and `isbn` speed up search and filter operations

### 5. Timestamps
- **Decision**: Include `created_at` and `updated_at` on both Book and Review models
- **Rationale**:
  - Useful for auditing and debugging
  - Enables chronological sorting
  - Common pattern in Django applications

### 6. ISBN Format
- **Decision**: Store ISBN as CharField(13) with validation
- **Rationale**:
  - ISBNs can be 10 or 13 characters
  - May contain hyphens
  - Validation ensures data quality

## Database Engine

- **Production**: PostgreSQL
- **Development**: Can use SQLite for local development (modify settings.py)

## Migration Strategy

All schema changes are managed through Django migrations:
- Initial migration: `books/migrations/0001_initial.py`
- Run migrations: `python manage.py migrate`
- Create new migrations: `python manage.py makemigrations`


