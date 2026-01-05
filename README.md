# Django-Based Clinical Study Reporting API

A Django REST API that simulates clinical study data and generates configurable reports. This project demonstrates backend software engineering skills including Django development, reusable data scripts, and complex reporting logic.

## Features

- **Clinical Study Data Models**: Studies, participants, visits, and measurements
- **Configurable Report Generation**: Generate study-specific reports with customizable parameters
- **Advanced Filtering & Search**: Filter and search studies and participants by multiple criteria
- **CSV Export**: Export reports to CSV format for analysis in Excel or other tools
- **Reusable Data Scripts**: Management commands for data modification and analysis
- **RESTful API**: Clean API endpoints for accessing study data and reports
- **Sample Data Generation**: Automated scripts to populate the database with realistic test data

## Tech Stack

- Python 3.8+
- Django 4.2
- Django REST Framework
- django-filter (for advanced filtering)
- SQLite (development) / PostgreSQL (production)

## Setup Instructions

### 1. Create and Activate Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Migrations

```bash
python manage.py migrate
```

### 4. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 5. Load Sample Data

```bash
python manage.py generate_sample_data
```

### 6. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`

## API Endpoints

### Root Endpoint

- `GET /` - API information and endpoint documentation (JSON response with all available endpoints)

### Studies

- `GET /api/studies/` - List all studies
- `GET /api/studies/{id}/` - Get study details
- `POST /api/studies/` - Create a new study

**Filtering & Search:**

- `?status={status}` - Filter by status (planning, recruiting, active, completed, terminated)
- `?start_date={YYYY-MM-DD}` - Filter studies starting from this date
- `?end_date={YYYY-MM-DD}` - Filter studies ending before this date
- `?search={term}` - Search across study_id, title, description, protocol_number
- `?ordering={field}` - Order results (e.g., `?ordering=-created_at` for newest first)

**Examples:**

```
GET /api/studies/?status=active
GET /api/studies/?search=neurological
GET /api/studies/?ordering=-start_date
```

### Participants

- `GET /api/participants/` - List all participants
- `GET /api/participants/{id}/` - Get participant details

**Filtering & Search:**

- `?study_id={id}` - Filter by study ID
- `?is_active={true/false}` - Filter by active status
- `?gender={M/F/O/U}` - Filter by gender
- `?age_min={number}` - Minimum age
- `?age_max={number}` - Maximum age
- `?enrollment_date_from={YYYY-MM-DD}` - Enrollment date from
- `?enrollment_date_to={YYYY-MM-DD}` - Enrollment date to
- `?search={term}` - Search by participant_id
- `?ordering={field}` - Order results

**Examples:**

```
GET /api/participants/?study_id=STUDY-001&is_active=true
GET /api/participants/?age_min=18&age_max=65
GET /api/participants/?search=P0001
```

### Reports

- `GET /api/reports/study/{study_id}/` - Generate study report
- `GET /api/reports/participant/{participant_id}/` - Generate participant report
- `GET /api/reports/custom/` - Generate custom report with query parameters

**Query Parameters for Study Reports:**

- `export` - Output format: `json` (default) or `csv`
- `format` - Also supported (use `export` to avoid DRF content negotiation conflicts)

**Query Parameters for Custom Reports:**

- `study_id` - Filter by study ID
- `start_date` - Filter visits from this date (YYYY-MM-DD)
- `end_date` - Filter visits up to this date (YYYY-MM-DD)
- `include_measurements` - Include measurement data (true/false)
- `format` - Output format: `json` (default) or `csv`

**Examples:**

```
GET /api/reports/study/STUDY-001/?export=csv
GET /api/reports/custom/?study_id=STUDY-001&start_date=2024-01-01&include_measurements=true&export=csv
```

**Note:** Use `export=csv` instead of `format=csv` to avoid conflicts with DRF's content negotiation. The `format` parameter is still supported for backward compatibility.

## Management Commands

### Generate Sample Data

```bash
python manage.py generate_sample_data --studies 3 --participants 50
```

### Data Modification Scripts

```bash
python manage.py update_visit_status --study-id 1 --status completed
python manage.py calculate_study_statistics --study-id 1
python manage.py export_study_data --study-id 1 --format csv
```

## Project Structure

```
client-study-report/
├── clinical_api/          # Main Django project
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── studies/               # Clinical studies app
│   ├── models.py         # Data models
│   ├── views.py          # API views
│   ├── serializers.py    # DRF serializers
│   ├── urls.py           # App URLs
│   └── management/       # Management commands
│       └── commands/
│           ├── generate_sample_data.py
│           ├── update_visit_status.py
│           ├── calculate_study_statistics.py
│           └── export_study_data.py
├── requirements.txt
├── manage.py
└── README.md
```

## Skills Demonstrated

- **Django & Python**: Core framework expertise with best practices
- **RESTful API Design**: Clean, well-structured API endpoints
- **Data Modeling**: Complex relational data structures for clinical trials
- **Reusable Scripts**: Management commands for data operations
- **Report Generation**: Configurable reporting logic with query optimization
- **Database Optimization**: Efficient queries for large datasets
