# Setup Guide

This guide will walk you through setting up the Book Review Platform on your local machine.

**Note**: The API is also available live at [https://abdulsami001.pythonanywhere.com/api/docs/](https://abdulsami001.pythonanywhere.com/api/docs/) for testing without local setup.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** (Python 3.11 recommended)
- **PostgreSQL 12+** (or use SQLite for development)
- **pip** (Python package manager)
- **Git** (for cloning the repository)

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd Django-task
```

## Step 2: Create a Virtual Environment

It's recommended to use a virtual environment to isolate project dependencies:

### On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

### On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

## Step 3: Install Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

This will install:
- Django 5.2.10
- Django REST Framework
- PostgreSQL adapter (psycopg2-binary)
- drf-spectacular (for Swagger documentation)
- python-dotenv (for environment variables)
- And other dependencies

## Step 4: Set Up Database

**Note**: The project includes PostgreSQL migrations that work with both SQLite and PostgreSQL. You can switch between them by changing the database configuration in `django_task/settings.py`. See [DATABASE_MIGRATIONS.md](DATABASE_MIGRATIONS.md) for details.

### Option A: Using PostgreSQL (Recommended for Production)

1. **Install PostgreSQL** (if not already installed):
   - Windows: Download from [PostgreSQL website](https://www.postgresql.org/download/windows/)
   - macOS: `brew install postgresql` or download from website
   - Linux: `sudo apt-get install postgresql postgresql-contrib`

2. **Create a PostgreSQL database**:
   ```bash
   # Login to PostgreSQL
   psql -U postgres
   
   # Create database
   CREATE DATABASE bookreview_db;
   
   # Create user (optional)
   CREATE USER bookreview_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE bookreview_db TO bookreview_user;
   
   # Exit PostgreSQL
   \q
   ```

3. **Configure environment variables**:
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

### Option B: Using SQLite (For Quick Development)

If you want to use SQLite instead of PostgreSQL for local development:

1. Modify `django_task/settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.sqlite3',
           'NAME': BASE_DIR / 'db.sqlite3',
       }
   }
   ```

2. No additional database setup required.

## Step 5: Run Migrations

Create and apply database migrations:

```bash
# Create migrations (if needed)
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

This will create all necessary database tables.

## Step 6: Create a Superuser (Optional)

Create an admin user to access the Django admin interface:

```bash
python manage.py createsuperuser
```

Follow the prompts to set username, email, and password.

## Step 7: Run the Development Server

Start the Django development server:

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

## Step 8: Verify Installation

1. **Access the API**:
   - API Root: `http://127.0.0.1:8000/api/`
   - Books: `http://127.0.0.1:8000/api/books/`
   - Reviews: `http://127.0.0.1:8000/api/reviews/`

2. **Access Swagger Documentation**:
   - Swagger UI: `http://127.0.0.1:8000/api/docs/`
   - ReDoc: `http://127.0.0.1:8000/api/redoc/`

3. **Access Admin Interface**:
   - Admin: `http://127.0.0.1:8000/admin/`
   - Login with the superuser credentials created in Step 6

## Troubleshooting

### Database Connection Errors

**Error**: `connection to server at "localhost" (::1), port 5432 failed`

**Solutions**:
1. Ensure PostgreSQL is running:
   - Windows: Check Services
   - macOS: `brew services start postgresql`
   - Linux: `sudo systemctl start postgresql`

2. Verify database credentials in `.env` file

3. Check if PostgreSQL is listening on the correct port (default: 5432)

### Migration Errors

**Error**: `django.db.utils.OperationalError: ...`

**Solutions**:
1. Ensure database exists and user has proper permissions
2. Check database connection settings in `.env`
3. Try running migrations again: `python manage.py migrate`

### Import Errors

**Error**: `ModuleNotFoundError: No module named '...'`

**Solutions**:
1. Ensure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check Python version: `python --version` (should be 3.8+)

### Port Already in Use

**Error**: `Error: That port is already in use`

**Solutions**:
1. Use a different port: `python manage.py runserver 8001`
2. Find and kill the process using port 8000:
   - Windows: `netstat -ano | findstr :8000` then `taskkill /PID <PID> /F`
   - macOS/Linux: `lsof -ti:8000 | xargs kill`

## Development Workflow

### Running Tests

```bash
python manage.py test
```

### Creating New Migrations

After modifying models:

```bash
python manage.py makemigrations
python manage.py migrate
```

### Accessing Django Shell

```bash
python manage.py shell
```

### Collecting Static Files (for production)

```bash
python manage.py collectstatic
```

## Environment Variables Reference

Create a `.env` file in the project root with the following variables:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# PostgreSQL Database Configuration
DB_NAME=bookreview_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

**Important**: Never commit the `.env` file to version control. It contains sensitive information.

## Next Steps

1. Read the [API Documentation](API_DOCUMENTATION.md) to understand available endpoints
2. Check [Schema Design](SCHEMA_DESIGN.md) for database structure
3. Review [ORM Queries](ORM_QUERIES.md) for complex query examples
4. Explore the Swagger UI at `http://127.0.0.1:8000/api/docs/`

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in settings
2. Configure proper `ALLOWED_HOSTS`
3. Use a production-grade database (PostgreSQL)
4. Set up proper secret key management
5. Configure static file serving
6. Set up HTTPS
7. Use environment variables for all sensitive data
8. Consider using a WSGI server like Gunicorn
9. Set up reverse proxy (Nginx)
10. Configure proper logging

## Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework Documentation](https://www.django-rest-framework.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
