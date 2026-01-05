"""
Utility functions for CSV export and data formatting
"""
import csv
from django.http import HttpResponse
from io import StringIO


def export_study_report_to_csv(report_data, study_id):
    """
    Export study report to CSV format
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="study_report_{study_id}.csv"'
    
    writer = csv.writer(response)
    
    # Study Information
    writer.writerow(['Study Report'])
    writer.writerow(['Study ID', report_data['study']['study_id']])
    writer.writerow(['Title', report_data['study']['title']])
    writer.writerow(['Status', report_data['study']['status']])
    writer.writerow(['Start Date', report_data['study']['start_date']])
    writer.writerow(['End Date', report_data['study']['end_date'] or 'N/A'])
    writer.writerow([])
    
    # Participant Statistics
    writer.writerow(['Participant Statistics'])
    writer.writerow(['Total Participants', report_data['participants']['total']])
    writer.writerow(['Active Participants', report_data['participants']['active']])
    writer.writerow(['Dropouts', report_data['participants']['dropouts']])
    writer.writerow(['Average Age', f"{report_data['participants']['age_statistics']['avg_age']:.1f}"])
    writer.writerow(['Min Age', report_data['participants']['age_statistics']['min_age']])
    writer.writerow(['Max Age', report_data['participants']['age_statistics']['max_age']])
    writer.writerow([])
    
    # Gender Distribution
    writer.writerow(['Gender Distribution'])
    writer.writerow(['Gender', 'Count'])
    for gender_item in report_data['participants']['gender_distribution']:
        gender_name = {'M': 'Male', 'F': 'Female', 'O': 'Other', 'U': 'Unknown'}.get(
            gender_item['gender'], gender_item['gender']
        )
        writer.writerow([gender_name, gender_item['count']])
    writer.writerow([])
    
    # Visit Statistics
    writer.writerow(['Visit Statistics'])
    writer.writerow(['Total Visits', report_data['visits']['total']])
    writer.writerow(['Completed Visits', report_data['visits']['completed']])
    writer.writerow(['Completion Rate (%)', f"{report_data['visits']['completion_rate']:.2f}"])
    writer.writerow([])
    
    # Visit Status Distribution
    writer.writerow(['Visit Status Distribution'])
    writer.writerow(['Status', 'Count'])
    for status_item in report_data['visits']['status_distribution']:
        writer.writerow([status_item['status'].title(), status_item['count']])
    writer.writerow([])
    
    # Measurement Statistics
    writer.writerow(['Measurement Statistics'])
    writer.writerow(['Total Measurements', report_data['measurements']['total']])
    writer.writerow([])
    
    # Measurement Type Distribution
    writer.writerow(['Measurement Type Distribution'])
    writer.writerow(['Type', 'Count'])
    for type_item in report_data['measurements']['type_distribution']:
        type_name = type_item['measurement_type'].replace('_', ' ').title()
        writer.writerow([type_name, type_item['count']])
    
    return response


def export_custom_report_to_csv(visit_data, filters):
    """
    Export custom report (visits) to CSV format
    """
    response = HttpResponse(content_type='text/csv')
    filename = f"custom_report_{filters.get('study_id', 'all')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    writer = csv.writer(response)
    
    # Write filters
    writer.writerow(['Custom Report'])
    if filters.get('study_id'):
        writer.writerow(['Study ID', filters['study_id']])
    if filters.get('start_date'):
        writer.writerow(['Start Date', filters['start_date']])
    if filters.get('end_date'):
        writer.writerow(['End Date', filters['end_date']])
    writer.writerow(['Total Visits', len(visit_data)])
    writer.writerow([])
    
    # Write header
    if visit_data and visit_data[0].get('measurements'):
        writer.writerow([
            'Visit ID', 'Participant ID', 'Study ID', 'Visit Number', 
            'Visit Name', 'Scheduled Date', 'Actual Date', 'Status',
            'Measurement Type', 'Measurement Name', 'Value', 'Unit', 'Text Value'
        ])
        
        # Write data rows
        for visit in visit_data:
            if visit.get('measurements'):
                for measurement in visit['measurements']:
                    writer.writerow([
                        visit['visit_id'],
                        visit['participant_id'],
                        visit['study_id'],
                        visit['visit_number'],
                        visit['visit_name'],
                        visit['scheduled_date'],
                        visit['actual_date'] or '',
                        visit['status'],
                        measurement['type'],
                        measurement['name'],
                        measurement['value'] or '',
                        measurement['unit'] or '',
                        measurement['text_value'] or '',
                    ])
            else:
                # Visit with no measurements
                writer.writerow([
                    visit['visit_id'],
                    visit['participant_id'],
                    visit['study_id'],
                    visit['visit_number'],
                    visit['visit_name'],
                    visit['scheduled_date'],
                    visit['actual_date'] or '',
                    visit['status'],
                    '', '', '', ''
                ])
    else:
        # No measurements included
        writer.writerow([
            'Visit ID', 'Participant ID', 'Study ID', 'Visit Number', 
            'Visit Name', 'Scheduled Date', 'Actual Date', 'Status'
        ])
        
        for visit in visit_data:
            writer.writerow([
                visit['visit_id'],
                visit['participant_id'],
                visit['study_id'],
                visit['visit_number'],
                visit['visit_name'],
                visit['scheduled_date'],
                visit['actual_date'] or '',
                visit['status'],
            ])
    
    return response

