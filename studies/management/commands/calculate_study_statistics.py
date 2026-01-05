"""
Management command to calculate and display study statistics
Reusable data analysis script
"""
from django.core.management.base import BaseCommand
from django.db.models import Count, Avg, Min, Max, Q
from studies.models import Study, Participant, Visit, Measurement


class Command(BaseCommand):
    help = 'Calculate and display statistics for a study'

    def add_arguments(self, parser):
        parser.add_argument(
            '--study-id',
            type=str,
            required=True,
            help='Study ID to calculate statistics for',
        )
        parser.add_argument(
            '--export',
            type=str,
            choices=['json', 'csv'],
            help='Export format (optional)',
        )

    def handle(self, *args, **options):
        study_id = options['study_id']
        export_format = options.get('export')
        
        try:
            study = Study.objects.get(study_id=study_id)
        except Study.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Study {study_id} not found'))
            return
        
        self.stdout.write(self.style.SUCCESS(f'\nStatistics for Study: {study.study_id} - {study.title}\n'))
        self.stdout.write('=' * 60)
        
        # Participant statistics
        participants = Participant.objects.filter(study=study)
        total_participants = participants.count()
        active_participants = participants.filter(is_active=True).count()
        
        age_stats = participants.aggregate(
            avg_age=Avg('age'),
            min_age=Min('age'),
            max_age=Max('age')
        )
        
        gender_dist = participants.values('gender').annotate(count=Count('id'))
        
        self.stdout.write('\nPARTICIPANT STATISTICS:')
        self.stdout.write(f'  Total Participants: {total_participants}')
        self.stdout.write(f'  Active Participants: {active_participants}')
        self.stdout.write(f'  Dropouts: {total_participants - active_participants}')
        self.stdout.write(f'  Average Age: {age_stats["avg_age"]:.1f} years')
        self.stdout.write(f'  Age Range: {age_stats["min_age"]} - {age_stats["max_age"]} years')
        self.stdout.write('  Gender Distribution:')
        for g in gender_dist:
            gender_name = dict(Participant.GENDER_CHOICES).get(g['gender'], g['gender'])
            self.stdout.write(f'    {gender_name}: {g["count"]} ({g["count"]/total_participants*100:.1f}%)')
        
        # Visit statistics
        visits = Visit.objects.filter(participant__study=study)
        total_visits = visits.count()
        visit_status_dist = visits.values('status').annotate(count=Count('id'))
        
        self.stdout.write('\nVISIT STATISTICS:')
        self.stdout.write(f'  Total Visits: {total_visits}')
        self.stdout.write('  Visit Status Distribution:')
        for v in visit_status_dist:
            status_name = dict(Visit.VISIT_STATUS_CHOICES).get(v['status'], v['status'])
            self.stdout.write(f'    {status_name}: {v["count"]} ({v["count"]/total_visits*100:.1f}%)')
        
        # Measurement statistics
        measurements = Measurement.objects.filter(visit__participant__study=study)
        total_measurements = measurements.count()
        measurement_type_dist = measurements.values('measurement_type').annotate(count=Count('id'))
        
        self.stdout.write('\nMEASUREMENT STATISTICS:')
        self.stdout.write(f'  Total Measurements: {total_measurements}')
        self.stdout.write('  Measurement Type Distribution:')
        for m in measurement_type_dist:
            type_name = dict(Measurement.MEASUREMENT_TYPES).get(m['measurement_type'], m['measurement_type'])
            self.stdout.write(f'    {type_name}: {m["count"]} ({m["count"]/total_measurements*100:.1f}%)')
        
        # Compliance metrics
        completed_visits = visits.filter(status='completed').count()
        scheduled_visits = visits.filter(status='scheduled').count()
        missed_visits = visits.filter(status='missed').count()
        
        self.stdout.write('\nCOMPLIANCE METRICS:')
        if total_visits > 0:
            completion_rate = (completed_visits / total_visits) * 100
            self.stdout.write(f'  Visit Completion Rate: {completion_rate:.1f}%')
        self.stdout.write(f'  Scheduled Visits: {scheduled_visits}')
        self.stdout.write(f'  Missed Visits: {missed_visits}')
        
        self.stdout.write('\n' + '=' * 60)
        
        if export_format == 'csv':
            self.stdout.write(self.style.WARNING('\nCSV export not yet implemented'))
        elif export_format == 'json':
            self.stdout.write(self.style.WARNING('\nJSON export not yet implemented'))

