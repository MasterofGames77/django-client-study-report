"""
Management command to export study data
Reusable data export script
"""
import csv
import json
from django.core.management.base import BaseCommand
from django.http import HttpResponse
from studies.models import Study, Participant, Visit, Measurement


class Command(BaseCommand):
    help = 'Export study data to CSV or JSON format'

    def add_arguments(self, parser):
        parser.add_argument(
            '--study-id',
            type=str,
            required=True,
            help='Study ID to export',
        )
        parser.add_argument(
            '--format',
            type=str,
            choices=['csv', 'json'],
            default='csv',
            help='Export format (csv or json)',
        )
        parser.add_argument(
            '--output',
            type=str,
            help='Output file path (optional, defaults to stdout)',
        )
        parser.add_argument(
            '--include-measurements',
            action='store_true',
            help='Include measurement data in export',
        )

    def handle(self, *args, **options):
        study_id = options['study_id']
        export_format = options['format']
        output_path = options.get('output')
        include_measurements = options.get('include_measurements', False)
        
        try:
            study = Study.objects.get(study_id=study_id)
        except Study.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Study {study_id} not found'))
            return
        
        participants = Participant.objects.filter(study=study).select_related('study')
        visits = Visit.objects.filter(participant__study=study).select_related('participant')
        
        if export_format == 'csv':
            self._export_csv(study, participants, visits, include_measurements, output_path)
        elif export_format == 'json':
            self._export_json(study, participants, visits, include_measurements, output_path)
    
    def _export_csv(self, study, participants, visits, include_measurements, output_path):
        """Export data to CSV format"""
        import sys
        
        output_file = open(output_path, 'w', newline='', encoding='utf-8') if output_path else sys.stdout
        
        # Export participants
        writer = csv.writer(output_file)
        writer.writerow(['Participant ID', 'Enrollment Date', 'Age', 'Gender', 'Active', 'Dropout Date'])
        
        for participant in participants:
            writer.writerow([
                participant.participant_id,
                participant.enrollment_date,
                participant.age,
                participant.gender,
                participant.is_active,
                participant.dropout_date or '',
            ])
        
        writer.writerow([])  # Empty row separator
        
        # Export visits
        writer.writerow(['Participant ID', 'Visit Number', 'Visit Name', 'Scheduled Date', 
                        'Actual Date', 'Status', 'Notes'])
        
        for visit in visits:
            writer.writerow([
                visit.participant.participant_id,
                visit.visit_number,
                visit.visit_name,
                visit.scheduled_date,
                visit.actual_date or '',
                visit.status,
                visit.notes,
            ])
        
        if include_measurements:
            writer.writerow([])  # Empty row separator
            writer.writerow(['Participant ID', 'Visit Number', 'Measurement Type', 'Name', 
                            'Value', 'Unit', 'Text Value', 'Recorded At'])
            
            measurements = Measurement.objects.filter(
                visit__participant__study=study
            ).select_related('visit__participant')
            
            for measurement in measurements:
                writer.writerow([
                    measurement.visit.participant.participant_id,
                    measurement.visit.visit_number,
                    measurement.measurement_type,
                    measurement.name,
                    measurement.value or '',
                    measurement.unit or '',
                    measurement.text_value or '',
                    measurement.recorded_at,
                ])
        
        if output_path:
            output_file.close()
            self.stdout.write(self.style.SUCCESS(f'Data exported to {output_path}'))
        else:
            self.stdout.write(self.style.SUCCESS('Data exported to stdout'))
    
    def _export_json(self, study, participants, visits, include_measurements, output_path):
        """Export data to JSON format"""
        import sys
        
        data = {
            'study': {
                'study_id': study.study_id,
                'title': study.title,
                'status': study.status,
                'start_date': str(study.start_date) if study.start_date else None,
                'end_date': str(study.end_date) if study.end_date else None,
            },
            'participants': [
                {
                    'participant_id': p.participant_id,
                    'enrollment_date': str(p.enrollment_date),
                    'age': p.age,
                    'gender': p.gender,
                    'is_active': p.is_active,
                    'dropout_date': str(p.dropout_date) if p.dropout_date else None,
                }
                for p in participants
            ],
            'visits': [
                {
                    'participant_id': v.participant.participant_id,
                    'visit_number': v.visit_number,
                    'visit_name': v.visit_name,
                    'scheduled_date': str(v.scheduled_date),
                    'actual_date': str(v.actual_date) if v.actual_date else None,
                    'status': v.status,
                    'notes': v.notes,
                }
                for v in visits
            ],
        }
        
        if include_measurements:
            measurements = Measurement.objects.filter(
                visit__participant__study=study
            ).select_related('visit__participant')
            
            data['measurements'] = [
                {
                    'participant_id': m.visit.participant.participant_id,
                    'visit_number': m.visit.visit_number,
                    'measurement_type': m.measurement_type,
                    'name': m.name,
                    'value': str(m.value) if m.value else None,
                    'unit': m.unit,
                    'text_value': m.text_value,
                    'recorded_at': m.recorded_at.isoformat(),
                }
                for m in measurements
            ]
        
        json_output = json.dumps(data, indent=2)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(json_output)
            self.stdout.write(self.style.SUCCESS(f'Data exported to {output_path}'))
        else:
            sys.stdout.write(json_output)
            self.stdout.write(self.style.SUCCESS('\nData exported to stdout'))

