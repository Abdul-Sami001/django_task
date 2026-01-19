# PythonAnywhere Deployment Guide

## Quick Deployment Steps

This guide will help you deploy the Book Review Platform to PythonAnywhere in under 15 minutes.

## Prerequisites

- PythonAnywhere account (free tier works): https://www.pythonanywhere.com
- GitHub repository with your code

## Step-by-Step Deployment

### Step 1: Clone Repository on PythonAnywhere

1. Log in to PythonAnywhere
2. Go to **Consoles** tab
3. Open a **Bash console**
4. Clone your repository:
   ```bash
   cd ~
   git clone https://github.com/yourusername/your-repo-name.git Django-task
   cd Django-task
   ```

### Step 2: Install Dependencies

In the Bash console:
```bash
pip3.10 install --user -r requirements.txt
```

### Step 3: Create Web App

1. Go to **Web** tab
2. Click **"Add a new web app"**
3. Choose **"Manual configuration"**
4. Select **Python 3.10**
5. Click **Next**

### Step 4: Configure WSGI File

1. In the Web tab, click on the **WSGI configuration file** link
2. Delete all existing content
3. Replace with this code:

```python
import os
import sys

# Add your project directory to the path
path = '/home/abdulsami001/Django-task'
if path not in sys.path:
    sys.path.insert(0, path)

# Set the Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'django_task.settings'

# Import Django's WSGI handler
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

**Important**: Replace `abdulsami001` with your PythonAnywhere username if different.

### Step 5: Run Migrations

In a Bash console:
```bash
cd ~/Django-task
python3.10 manage.py migrate
```

### Step 6: Create Superuser

```bash
python3.10 manage.py createsuperuser
```

Follow the prompts to create an admin user.

### Step 7: Collect Static Files

```bash
python3.10 manage.py collectstatic --noinput
```

### Step 8: Configure Static Files

1. Go to **Web** tab
2. Scroll down to **Static files** section
3. Add a new mapping:
   - **URL**: `/static/`
   - **Directory**: `/home/abdulsami001/Django-task/staticfiles`

### Step 9: Reload Web App

1. Go to **Web** tab
2. Click the green **"Reload"** button

### Step 10: Test Your Deployment

Your API will be available at:
- **Main API**: `https://abdulsami001.pythonanywhere.com/api/`
- **Swagger Docs**: `https://abdulsami001.pythonanywhere.com/api/docs/`
- **ReDoc**: `https://abdulsami001.pythonanywhere.com/api/redoc/`
- **Admin Panel**: `https://abdulsami001.pythonanywhere.com/admin/`

## Troubleshooting

### Error: Module not found

**Solution**: Make sure you installed dependencies:
```bash
pip3.10 install --user -r requirements.txt
```

### Error: No module named 'django_task'

**Solution**: Check the path in your WSGI file matches your actual project location.

### Static files not loading

**Solution**: 
1. Run `python3.10 manage.py collectstatic`
2. Verify static files mapping in Web tab
3. Reload the web app

### Database errors

**Solution**: Make sure migrations ran successfully:
```bash
python3.10 manage.py migrate
```

### 500 Internal Server Error

**Solution**: Check the error log in the Web tab for details. Common issues:
- Missing dependencies
- Incorrect WSGI configuration
- Database migration issues

## Updating Your Code

When you push updates to GitHub:

1. In Bash console:
   ```bash
   cd ~/Django-task
   git pull
   ```

2. If you added new dependencies:
   ```bash
   pip3.10 install --user -r requirements.txt
   ```

3. If you changed models:
   ```bash
   python3.10 manage.py migrate
   python3.10 manage.py collectstatic --noinput
   ```

4. Reload the web app in the Web tab

## Environment Variables (Optional)

If you need to set environment variables:

1. Go to **Web** tab
2. Scroll to **Environment variables** section
3. Add variables like:
   - `SECRET_KEY`: Your Django secret key
   - `DEBUG`: `False` (already set in code)

## Free Tier Limitations

- **CPU time**: Limited per day
- **Outbound internet**: Limited
- **File storage**: 512 MB
- **Web app**: One web app allowed

## Security Notes

- `DEBUG` is automatically set to `False` on PythonAnywhere
- `ALLOWED_HOSTS` is automatically configured
- SQLite database is used (perfect for demos)
- HTTPS is enabled by default

## Quick Reference

**Your URLs:**
- API Root: `https://abdulsami001.pythonanywhere.com/api/`
- Swagger: `https://abdulsami001.pythonanywhere.com/api/docs/`
- Admin: `https://abdulsami001.pythonanywhere.com/admin/`

**Common Commands:**
```bash
# Navigate to project
cd ~/Django-task

# Install dependencies
pip3.10 install --user -r requirements.txt

# Run migrations
python3.10 manage.py migrate

# Collect static files
python3.10 manage.py collectstatic --noinput

# Create superuser
python3.10 manage.py createsuperuser

# Update code from GitHub
git pull
```

## Support

If you encounter issues:
1. Check the error log in the Web tab
2. Verify all steps were completed
3. Ensure dependencies are installed
4. Check that migrations ran successfully
