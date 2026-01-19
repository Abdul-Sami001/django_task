# Book Review Platform

A Django REST API for managing books and reviews. This platform allows users to add books and write reviews, with complex ORM queries for analytics and reporting.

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

8. **Access the API**:
   - API: `http://127.0.0.1:8000/api/`
   - Swagger UI: `http://127.0.0.1:8000/api/docs/`
   - Admin: `http://127.0.0.1:8000/admin/`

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
├── books/                    # Main application
│   ├── migrations/           # Database migrations
│   ├── models.py            # Book and Review models
│   ├── views.py             # API views
│   ├── serializers.py       # API serializers
│   ├── queries.py           # Complex ORM queries
│   ├── urls.py              # URL routing
│   └── admin.py             # Admin configuration
├── django_task/              # Project settings
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration
├── docs/                     # Documentation
│   ├── API_DOCUMENTATION.md  # API endpoint docs
│   ├── SCHEMA_DESIGN.md     # Database schema
│   ├── ORM_QUERIES.md       # Query documentation
│   └── SETUP.md             # Setup guide
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Documentation

- [Setup Guide](docs/SETUP.md) - Detailed setup instructions
- [API Documentation](docs/API_DOCUMENTATION.md) - Complete API reference (includes authentication)
- [Schema Design](docs/SCHEMA_DESIGN.md) - Database schema and design decisions
- [ORM Queries](docs/ORM_QUERIES.md) - Complex query documentation
- [Database Migrations](docs/DATABASE_MIGRATIONS.md) - PostgreSQL migrations guide and database switching
- [PythonAnywhere Deployment](docs/PYTHONANYWHERE_DEPLOYMENT.md) - Quick deployment guide for PythonAnywhere

## Swagger Documentation

Interactive API documentation is available at:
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

## Quick Deployment (PythonAnywhere)

For a quick demo deployment without PostgreSQL setup:

1. **Sign up** at [PythonAnywhere](https://www.pythonanywhere.com) (free tier)
2. **Clone your repository** in a Bash console
3. **Install dependencies**: `pip3.10 install --user -r requirements.txt`
4. **Create web app** (Manual configuration, Python 3.10)
5. **Configure WSGI file** (see [PythonAnywhere Deployment Guide](docs/PYTHONANYWHERE_DEPLOYMENT.md))
6. **Run migrations**: `python3.10 manage.py migrate`
7. **Create superuser**: `python3.10 manage.py createsuperuser`
8. **Reload web app**

Your API will be live at:
- **Swagger Docs**: `https://abdulsami001.pythonanywhere.com/api/docs/`
- **Admin Panel**: `https://abdulsami001.pythonanywhere.com/admin/`

See [PythonAnywhere Deployment Guide](docs/PYTHONANYWHERE_DEPLOYMENT.md) for detailed instructions.

## License

This project is part of a hiring task submission.

## Author

Developed as part of a Django developer hiring task.

## Acknowledgments

- Django REST Framework for the excellent API toolkit
- drf-spectacular for Swagger/OpenAPI documentation
- PostgreSQL community for the robust database system
