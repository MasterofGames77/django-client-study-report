# Step-by-Step Setup Guide

This guide will walk you through setting up and running the Django Clinical Study Reporting API project.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for version control)

## Step 1: Verify Python Installation

Open your terminal/command prompt and verify Python is installed:

```bash
python --version
# or
python3 --version
```

You should see Python 3.8 or higher.

## Step 2: Navigate to Project Directory

```bash
cd /DevAcc2026/2026-01/client-study-report
```

Or if you're using Windows with Git Bash:

```bash
cd C:/Users/mgamb/DevAcc2026/2026-01/client-study-report
```

## Step 3: Create Virtual Environment

A virtual environment isolates your project dependencies from other Python projects.

> **⚠️ If you get "Permission Denied" error:** This usually means a `venv` folder already exists with permission issues. Delete it first:
>
> ```bash
> rm -rf venv  # Git Bash
> # or
> rmdir /s venv  # Windows Command Prompt
> ```
>
> Then try creating the virtual environment again.

**Windows Command Prompt:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Windows Git Bash:**

```bash
python -m venv venv
source venv/Scripts/activate
```

**Linux/Mac:**

```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the beginning of your command prompt, indicating the virtual environment is active.

## Step 4: Install Dependencies

With your virtual environment activated, install all required packages:

```bash
pip install -r requirements.txt
```

This will install:

- Django 4.2.7
- Django REST Framework 3.14.0
- django-cors-headers 4.3.1
- psycopg2-binary 2.9.9 (for PostgreSQL support)

## Step 5: Run Database Migrations

Django uses migrations to create database tables. Run:

```bash
python manage.py migrate
```

This creates the SQLite database file (`db.sqlite3`) and all necessary tables.

## Step 6: Create Superuser (Optional)

Create an admin user to access the Django admin interface:

```bash
python manage.py createsuperuser
```

Follow the prompts to set a username, email, and password.

## Step 7: Generate Sample Data

Populate the database with realistic test data:

```bash
python manage.py generate_sample_data --studies 3 --participants 50
```

This creates:

- 3 clinical studies
- 50 participants per study (150 total)
- Multiple visits per participant
- Various measurements (vital signs, lab results, etc.)

You can adjust the numbers:

```bash
python manage.py generate_sample_data --studies 5 --participants 100
```

## Step 8: Start the Development Server

```bash
python manage.py runserver
```

You should see output like:

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

## Step 9: Test the API

Open your web browser or use a tool like curl/Postman to test the endpoints:

### API Root (Endpoint Information)

```
http://127.0.0.1:8000/
```

This will show a JSON response with all available API endpoints and documentation links.

### View All Studies

```
http://127.0.0.1:8000/api/studies/
```

### View Study Details

```
http://127.0.0.1:8000/api/studies/1/
```

### Generate Study Report

```
http://127.0.0.1:8000/api/reports/study/STUDY-001/
```

### Generate Custom Report

```
http://127.0.0.1:8000/api/reports/custom/?study_id=STUDY-001&start_date=2024-01-01&include_measurements=true
```

### Access Django Admin

```
http://127.0.0.1:8000/admin/
```

Login with the superuser credentials you created in Step 6.

## Step 10: Test Management Commands

Try the reusable data modification scripts:

### Update Visit Status

```bash
python manage.py update_visit_status --study-id STUDY-001 --status completed
```

### Calculate Study Statistics

```bash
python manage.py calculate_study_statistics --study-id STUDY-001
```

### Export Study Data

```bash
python manage.py export_study_data --study-id STUDY-001 --format csv --output study_data.csv
python manage.py export_study_data --study-id STUDY-001 --format json --output study_data.json
```

## Troubleshooting

### Issue: "Permission denied" when creating virtual environment

**Solution:** This is the most common issue during setup. The `venv` folder likely already exists with permission issues. Try these steps in order:

1. **Delete the existing `venv` folder and recreate it** (most common fix):

   ```bash
   # Git Bash:
   rm -rf venv
   python -m venv venv

   # Windows Command Prompt:
   rmdir /s venv
   python -m venv venv
   ```

2. **If that doesn't work, run terminal as Administrator:**

   - Right-click on Cursor/terminal → "Run as Administrator"
   - Then try deleting and recreating venv again

3. **Check if antivirus is blocking it:**
   - Temporarily disable antivirus
   - Try creating venv again
   - Re-enable antivirus after setup

### Issue: "No such file or directory" error but `(venv)` shows in prompt

**Solution:** Your shell still thinks the virtual environment is active, but the `venv` folder was deleted. Deactivate first, then recreate:

```bash
# Deactivate the stale virtual environment
deactivate

# Delete any remaining venv folder (if it exists)
rm -rf venv

# Create a fresh virtual environment
python -m venv venv

# Activate it
source venv/Scripts/activate  # Git Bash
# or
venv\Scripts\activate  # Windows Command Prompt
```

**Note:** If `python -m venv venv` still fails, try using the full path to Python:

```bash
# Find your Python path first
which python
# Then use it to create venv (replace with your actual path)
/c/path/to/python -m venv venv
```

### Issue: "python: command not found"

**Solution:** Use `python3` instead of `python`, or ensure Python is in your PATH.

### Issue: "pip: command not found"

**Solution:** Install pip or use `python -m pip` instead.

### Issue: "ModuleNotFoundError: No module named 'django'"

**Solution:** Make sure your virtual environment is activated and you've run `pip install -r requirements.txt`.

**Important:** Always activate your virtual environment before running Django commands:

```bash
# Git Bash:
source venv/Scripts/activate

# Windows Command Prompt:
venv\Scripts\activate
```

You should see `(venv)` at the start of your prompt when it's activated.

### Issue: "ModuleNotFoundError: No module named 'django.backends'" during migrate

**Solution:** This error has been fixed in the project. If you encounter it, make sure you're using the latest version of `clinical_api/settings.py`. The template backend should be `'django.template.backends.django.DjangoTemplates'` (not `'django.backends.django.DjangoTemplates'`).

### Issue: "Port 8000 already in use"

**Solution:** Use a different port:

```bash
python manage.py runserver 8001
```

### Issue: Database errors

**Solution:** Delete `db.sqlite3` and run migrations again:

```bash
rm db.sqlite3  # or del db.sqlite3 on Windows
python manage.py migrate
```

### Issue: "bash: venvScriptsactivate: command not found" (Git Bash)

**Solution:** In Git Bash, you must use forward slashes and the `source` command:

```bash
source venv/Scripts/activate
```

Not `venv\Scripts\activate` (backslashes don't work in Git Bash).

## Next Steps

1. Explore the API endpoints using the browser or Postman
2. Review the code structure in `studies/models.py`, `studies/views.py`, and `studies/serializers.py`
3. Customize the models and reports to match your needs
4. Add authentication if needed (Django REST Framework supports JWT, OAuth, etc.)
5. Deploy to production (Heroku, AWS, etc.)

## Project Structure Overview

```
client-study-report/
├── clinical_api/              # Main Django project
│   ├── settings.py           # Project settings
│   ├── urls.py               # Main URL configuration
│   └── wsgi.py               # WSGI configuration
├── studies/                   # Clinical studies app
│   ├── models.py             # Data models (Study, Participant, Visit, Measurement)
│   ├── views.py              # API views and report generation
│   ├── serializers.py        # DRF serializers
│   ├── urls.py               # App URL routes
│   ├── admin.py              # Django admin configuration
│   └── management/           # Management commands
│       └── commands/
│           ├── generate_sample_data.py
│           ├── update_visit_status.py
│           ├── calculate_study_statistics.py
│           └── export_study_data.py
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
└── SETUP_GUIDE.md           # This file
```

## Skills Demonstrated

This project showcases:

- ✅ Django framework expertise
- ✅ RESTful API design
- ✅ Complex data modeling
- ✅ Reusable management commands
- ✅ Configurable report generation
- ✅ Database query optimization
- ✅ Best practices in Python/Django development
