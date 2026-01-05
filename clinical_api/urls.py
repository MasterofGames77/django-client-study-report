"""
URL configuration for clinical_api project.
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def api_root(request):
    """Root endpoint providing API information"""
    return JsonResponse({
        'message': 'Django Clinical Study Reporting API',
        'version': '1.0',
        'endpoints': {
            'studies': '/api/studies/',
            'participants': '/api/participants/',
            'reports': {
                'study_report': '/api/reports/study/{study_id}/',
                'participant_report': '/api/reports/participant/{participant_id}/?study_id={study_id}',
                'custom_report': '/api/reports/custom/?study_id={study_id}&start_date={date}&end_date={date}&include_measurements=true',
            },
        },
        'admin': '/admin/',
        'features': {
            'filtering': 'All list endpoints support filtering, search, and ordering',
            'csv_export': 'Reports support CSV export via ?export=csv parameter',
        },
        'documentation': {
            'readme': 'See README.md for full API documentation',
            'examples': {
                'list_studies': 'GET /api/studies/',
                'filter_studies': 'GET /api/studies/?status=active&search=neurological',
                'study_details': 'GET /api/studies/1/',
                'study_report': 'GET /api/reports/study/STUDY-001/',
                'study_report_csv': 'GET /api/reports/study/STUDY-001/?export=csv',
                'custom_report': 'GET /api/reports/custom/?study_id=STUDY-001&start_date=2024-01-01&include_measurements=true',
                'custom_report_csv': 'GET /api/reports/custom/?study_id=STUDY-001&export=csv',
            }
        }
    })

urlpatterns = [
    path('', api_root, name='api-root'),
    path('admin/', admin.site.urls),
    path('api/', include('studies.urls')),
]

