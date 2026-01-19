# Book Review Platform

A Django REST API for managing books and reviews. This platform allows users to add books and write reviews, with complex ORM queries for analytics and reporting.

## 🌐 Live Demo

The API is now live and accessible at:
- **Swagger UI**: [https://abdulsami001.pythonanywhere.com/api/docs/](https://abdulsami001.pythonanywhere.com/api/docs/)
- **ReDoc**: [https://abdulsami001.pythonanywhere.com/api/redoc/](https://abdulsami001.pythonanywhere.com/api/redoc/)
- **API Root**: [https://abdulsami001.pythonanywhere.com/api/](https://abdulsami001.pythonanywhere.com/api/)
- **Admin Panel**: [https://abdulsami001.pythonanywhere.com/admin/](https://abdulsami001.pythonanywhere.com/admin/)

## Features

- **Book Management**: Create, list, and retrieve books
- **Review System**: Users can review books (one review per user per book)
- **Top-Rated Books**: Get the top 3 highest-rated books with average ratings
- **Complex Queries**: Optimized ORM queries for analytics
- **RESTful API**: Complete REST API with Swagger documentation
- **PostgreSQL Support**: Production-ready database configuration

## Tech Stack

- **Django 5.2.10**: Web framework
- **Django REST Framework**: REST API toolkit
- **PostgreSQL**: Database (SQLite supported for development)
- **drf-spectacular**: OpenAPI/Swagger documentation
- **Python 3.8+**: Programming language

## Quick Start

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12+ (or SQLite for development)
- pip

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Django-task
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```env
   DB_NAME=bookreview_db
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ```

5. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Create superuser** (optional):
   ```bash
   python manage.py createsuperuser
   ```

7. **Run development server**:
   ```bash
   python manage.py runserver
   ```

8. **Access the API** (Local Development):
   - API: `http://127.0.0.1:8000/api/`
   - Swagger UI: `http://127.0.0.1:8000/api/docs/`
   - Admin: `http://127.0.0.1:8000/admin/`

**Or use the live production API**: [https://abdulsami001.pythonanywhere.com/api/docs/](https://abdulsami001.pythonanywhere.com/api/docs/)

For detailed setup instructions, see [docs/SETUP.md](docs/SETUP.md).

## Database Schema

The platform uses three main entities:

### User (Django Built-in)
- `id`: Primary key
- `username`: Username (mapped to "name" in API)
- `email`: Email address

### Book
- `id`: Primary key
- `title`: Book title
- `author`: Author name
- `published_date`: Publication date
- `isbn`: Unique ISBN identifier
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

### Review
- `id`: Primary key
- `user`: Foreign key to User
- `book`: Foreign key to Book
- `rating`: Rating from 1 to 5
- `review_text`: Review content
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

**Constraints**:
- A user can only review a book once (unique constraint on `user`, `book`)
- Rating must be between 1 and 5
- ISBN must be unique

For detailed schema documentation, see [docs/SCHEMA_DESIGN.md](docs/SCHEMA_DESIGN.md).

## Database Configuration & Migrations

### PostgreSQL Migrations

The project includes **PostgreSQL migrations** that are ready to use. The migrations in `books/migrations/0001_initial.py` are **database-agnostic** and work with both SQLite and PostgreSQL.

### Switching Between Databases

You can easily switch between SQLite (for development) and PostgreSQL (for production) by modifying `django_task/settings.py`:

#### Using SQLite (Default - for development)
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

#### Using PostgreSQL (for production)
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'bookreview_db'),
        'USER': os.getenv('DB_USER', 'postgres'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'postgres'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
```

**Important**: The same migrations work for both databases! Just switch the database configuration and run:
```bash
python manage.py migrate
```

### Migration Files

All migration files are located in `books/migrations/`:
- `0001_initial.py` - Creates Book and Review models with all constraints
  - Unique constraint on `(user, book)` for reviews
  - All indexes and field validations
  - Works identically on both SQLite and PostgreSQL

For detailed migration documentation, see [docs/DATABASE_MIGRATIONS.md](docs/DATABASE_MIGRATIONS.md).

## API Endpoints

### Books

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/books/` | List all books (paginated) |
| POST | `/api/books/` | Create a new book |
| GET | `/api/books/{id}/` | Retrieve a specific book |
| GET | `/api/books/top-rated/` | Get top 3 highest-rated books |

### Reviews

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/reviews/` | List all reviews (paginated) |
| POST | `/api/reviews/` | Create a new review |
| GET | `/api/reviews/{id}/` | Retrieve a specific review |
| GET | `/api/reviews/?book_id={id}` | List reviews for a book |

### Example Requests

**Create a Book**:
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

**Create a Review**:
```bash
curl -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Content-Type: application/json" \
  -d '{
    "book": 1,
    "rating": 5,
    "review_text": "Excellent book!"
  }'
```

**Get Top-Rated Books**:
```bash
curl http://127.0.0.1:8000/api/books/top-rated/
```

For complete API documentation, see [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md).

## ORM Queries

The platform implements four complex ORM queries:

### 1. Top 3 Books by Average Rating
Returns books with highest average rating, including review count.

```python
from books.queries import get_top_rated_books

top_books = get_top_rated_books(limit=3)
```

### 2. Users with More Than 5 Reviews
Returns users who have reviewed more than 5 books.

```python
from books.queries import get_users_with_more_than_n_reviews

active_users = get_users_with_more_than_n_reviews(min_reviews=5)
```

### 3. Most Active Reviewer
Returns the user with the maximum number of reviews.

```python
from books.queries import get_most_active_reviewer

reviewer = get_most_active_reviewer()
```

### 4. Book Reviews with Reviewer Info
Returns all reviews for a book, sorted by highest rating.

```python
from books.queries import get_book_reviews_with_reviewer_info

reviews = get_book_reviews_with_reviewer_info(book_id=1)
```

For detailed query documentation, see [docs/ORM_QUERIES.md](docs/ORM_QUERIES.md).

## Project Structure

```
Django-task/
├── books/                    # Main Django application
│   ├── migrations/           # Database migration files
│   │   └── 0001_initial.py  # Initial schema migration (PostgreSQL-ready)
│   ├── models.py            # Book and Review model definitions
│   ├── views.py             # API ViewSets (Books, Reviews, Analytics)
│   ├── serializers.py       # DRF serializers for API serialization
│   ├── queries.py           # Complex ORM query functions
│   ├── urls.py              # URL routing for books app
│   ├── auth_views.py        # Authentication views (register, login, profile)
│   ├── admin.py             # Django admin configuration
│   ├── tests.py             # Comprehensive test suite (53 tests)
│   └── apps.py              # App configuration
├── django_task/              # Django project configuration
│   ├── settings.py          # Django settings (supports SQLite & PostgreSQL)
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI configuration for deployment
│   └── asgi.py              # ASGI configuration
├── docs/                     # Documentation directory
│   ├── API_DOCUMENTATION.md  # Complete API reference with examples
│   ├── SCHEMA_DESIGN.md     # Database schema design and ERD
│   ├── Database-Diagram.png  # Visual database ERD diagram (dbdiagram.io)
│   ├── ORM_QUERIES.md       # Complex ORM query documentation
│   ├── DATABASE_MIGRATIONS.md # PostgreSQL migrations guide
│   ├── ONE_REVIEW_CONSTRAINT.md # One-review-per-user-per-book implementation
│   ├── SETUP.md             # Detailed setup and installation guide
│   └── DJANO_Hiring Task.pdf # Original task requirements
├── manage.py                 # Django management script
├── requirements.txt          # Python package dependencies
├── .gitignore               # Git ignore rules
└── README.md                # This file (project overview)
```

## Documentation

### Core Documentation Files

- **[API Documentation](docs/API_DOCUMENTATION.md)** - Complete API reference with all endpoints, authentication, request/response examples, and cURL commands. **Read this for API usage.**

- **[Schema Design](docs/SCHEMA_DESIGN.md)** - Database schema design, entity relationships, field descriptions, and constraints. Includes text-based ERD and reference to visual diagram.

- **[Database Diagram](docs/Database-Diagram.png)** - Visual Entity Relationship Diagram (ERD) generated using dbdiagram.io showing all tables, relationships, and constraints. **View this for a visual representation of the database structure.**

- **[ORM Queries](docs/ORM_QUERIES.md)** - Detailed documentation of all four complex ORM queries with explanations, examples, and performance considerations. **Read this to understand the query implementations.**

- **[Database Migrations](docs/DATABASE_MIGRATIONS.md)** - Guide for PostgreSQL migrations, database switching (SQLite ↔ PostgreSQL), and migration compatibility. **Read this for database setup and migration information.**

- **[One Review Constraint](docs/ONE_REVIEW_CONSTRAINT.md)** - Detailed explanation of how the "one review per user per book" constraint is enforced at database, serializer, and view levels. **Read this to understand the constraint implementation.**

- **[Setup Guide](docs/SETUP.md)** - Step-by-step installation and setup instructions for local development. **Read this when setting up the project locally.**

## Swagger Documentation

Interactive API documentation is available at:

### Production (Live)
- **Swagger UI**: [https://abdulsami001.pythonanywhere.com/api/docs/](https://abdulsami001.pythonanywhere.com/api/docs/)
- **ReDoc**: [https://abdulsami001.pythonanywhere.com/api/redoc/](https://abdulsami001.pythonanywhere.com/api/redoc/)
- **OpenAPI Schema**: [https://abdulsami001.pythonanywhere.com/api/schema/](https://abdulsami001.pythonanywhere.com/api/schema/)

### Local Development
- **Swagger UI**: `http://127.0.0.1:8000/api/docs/`
- **ReDoc**: `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema**: `http://127.0.0.1:8000/api/schema/`

## Testing

Run tests:
```bash
python manage.py test
```

## Development

### Creating Migrations

After modifying models:
```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Shell

Access Django shell:
```bash
python manage.py shell
```

### Admin Interface

Access the admin interface at `http://127.0.0.1:8000/admin/` after creating a superuser.

## Environment Variables

Create a `.env` file in the project root:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# PostgreSQL Database
DB_NAME=bookreview_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

**Important**: Never commit the `.env` file to version control.

## Testing

The project includes a comprehensive test suite with **53 tests** covering:
- Model tests (constraints, validations, relationships)
- API endpoint tests (all CRUD operations)
- Authentication tests (registration, login, JWT tokens)
- ORM query tests (all complex queries)
- Serializer tests
- Integration tests (complete workflows)
- Permission and constraint tests

Run tests:
```bash
python manage.py test
```

Run specific test class:
```bash
python manage.py test books.tests.BooksAPITest
```

Run with verbose output:
```bash
python manage.py test --verbosity=2
```

## License

This project is part of a hiring task submission.

## Author

Developed as part of a Django developer hiring task.

## Acknowledgments

- Django REST Framework for the excellent API toolkit
- drf-spectacular for Swagger/OpenAPI documentation
- PostgreSQL community for the robust database system
