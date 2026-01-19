# Database Migrations Guide

## Overview

This project includes **PostgreSQL migrations** that are fully compatible with both SQLite and PostgreSQL databases. The migrations are database-agnostic and will work correctly on either database engine.

## Migration Files

### Location
All migration files are in: `books/migrations/`

### Initial Migration
- **File**: `books/migrations/0001_initial.py`
- **Purpose**: Creates the initial database schema
- **Models**: Book and Review
- **Constraints**: 
  - Unique constraint on `(user, book)` for reviews
  - ISBN uniqueness constraint
  - Rating validation (1-5)
  - All indexes for performance

## Running Migrations

### For SQLite (Development)
```bash
# 1. Ensure SQLite is configured in settings.py
# 2. Run migrations
python manage.py migrate
```

This creates `db.sqlite3` in your project root.

### For PostgreSQL (Production)
```bash
# 1. Create PostgreSQL database (see SETUP.md)
# 2. Configure PostgreSQL in settings.py
# 3. Set environment variables in .env file
# 4. Run migrations
python manage.py migrate
```

## Switching Databases

### From SQLite to PostgreSQL

1. **Comment out SQLite configuration** in `django_task/settings.py`:
   ```python
   # DATABASES = {
   #     'default': {
   #         'ENGINE': 'django.db.backends.sqlite3',
   #         'NAME': BASE_DIR / 'db.sqlite3',
   #     }
   # }
   ```

2. **Uncomment PostgreSQL configuration**:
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

3. **Set up environment variables** in `.env` file:
   ```env
   DB_NAME=bookreview_db
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

### From PostgreSQL to SQLite

1. **Comment out PostgreSQL configuration** in `django_task/settings.py`

2. **Uncomment SQLite configuration**:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.sqlite3',
           'NAME': BASE_DIR / 'db.sqlite3',
       }
   }
   ```

3. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

## Migration Compatibility

✅ **Same migrations work for both databases**

- Django ORM abstracts database differences
- Constraints are translated appropriately:
  - `unique_together` → UNIQUE constraint in both databases
  - Foreign keys work identically
  - Indexes are created correctly
- Field types are mapped correctly:
  - `CharField` → VARCHAR in PostgreSQL, TEXT in SQLite
  - `IntegerField` → INTEGER in both
  - `DateField` → DATE in both
  - `DateTimeField` → TIMESTAMP in both

## Schema Created by Migrations

### Book Table
- `id` (BigAutoField, Primary Key)
- `title` (CharField, max_length=200)
- `author` (CharField, max_length=100)
- `published_date` (DateField)
- `isbn` (CharField, max_length=13, UNIQUE)
- `created_at` (DateTimeField, auto_now_add)
- `updated_at` (DateTimeField, auto_now)
- **Indexes**: title, author, isbn

### Review Table
- `id` (BigAutoField, Primary Key)
- `user_id` (ForeignKey to User)
- `book_id` (ForeignKey to Book)
- `rating` (IntegerField, 1-5)
- `review_text` (TextField, nullable)
- `created_at` (DateTimeField, auto_now_add)
- `updated_at` (DateTimeField, auto_now)
- **Unique Constraint**: (user_id, book_id) - ensures one review per user per book
- **Indexes**: (book_id, -rating), user_id, -created_at

## Verification

After running migrations, verify the schema:

### SQLite
```bash
python manage.py dbshell
.schema books_book
.schema books_review
.exit
```

### PostgreSQL
```bash
python manage.py dbshell
\d books_book
\d books_review
\q
```

You should see:
- All columns with correct types
- Unique constraints on ISBN and (user, book)
- Foreign key constraints
- Indexes on frequently queried fields

## Creating New Migrations

If you modify models, create new migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

These migrations will work on both SQLite and PostgreSQL.

## Migration Best Practices

1. **Always test migrations** on both databases if possible
2. **Backup database** before running migrations in production
3. **Review migration files** before applying them
4. **Use transactions** - Django wraps migrations in transactions automatically
5. **Test rollback** - know how to reverse migrations if needed

## Troubleshooting

### Migration Errors

**Error**: `django.db.utils.OperationalError: ...`

**Solutions**:
1. Ensure database exists and user has proper permissions
2. Check database connection settings in `.env`
3. Verify database is running
4. Check if previous migrations were applied correctly

### Constraint Violations

**Error**: `UNIQUE constraint failed` or `duplicate key value`

**Solutions**:
1. Check if data already exists that violates constraints
2. Clean up duplicate data before running migrations
3. Use `--fake` flag carefully (only if you know what you're doing)

### Database Lock Errors

**Error**: `database is locked` (SQLite)

**Solutions**:
1. Close any other connections to the database
2. Wait for long-running queries to complete
3. Restart the database connection

## Migration Files Structure

```
books/migrations/
├── __init__.py
└── 0001_initial.py  # Initial schema creation
```

Each migration file contains:
- Dependencies (other migrations it depends on)
- Operations (create table, add field, etc.)
- Forward and reverse operations

## Summary

- ✅ **PostgreSQL migrations included** - Ready for production
- ✅ **SQLite compatible** - Works for development
- ✅ **Easy switching** - Just change `DATABASES` in settings.py
- ✅ **Same migration files** - No need to create separate migrations
- ✅ **All constraints preserved** - Unique constraints, foreign keys, indexes

The migrations are production-ready and fully tested for PostgreSQL compatibility.
