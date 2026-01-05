"""
Management command to update visit statuses for a study
Reusable data modification script
"""
from django.core.management.base import BaseCommand
from django.core.exceptions import ValidationError
from studies.models import Study, Visit


class Command(BaseCommand):
    help = 'Update visit statuses for participants in a study'

    def add_arguments(self, parser):
        parser.add_argument(
            '--study-id',
            type=str,
            required=True,
            help='Study ID to update visits for',
        )
        parser.add_argument(
            '--status',
            type=str,
            required=True,
            choices=['scheduled', 'completed', 'missed', 'cancelled'],
            help='New status for visits',
        )
        parser.add_argument(
            '--visit-number',
            type=int,
            help='Specific visit number to update (optional)',
        )
        parser.add_argument(
            '--participant-id',
            type=str,
            help='Specific participant ID to update (optional)',
        )

    def handle(self, *args, **options):
        study_id = options['study_id']
        new_status = options['status']
        visit_number = options.get('visit_number')
        participant_id = options.get('participant_id')
        
        try:
            study = Study.objects.get(study_id=study_id)
        except Study.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'Study {study_id} not found'))
            return
        
        # Build queryset
        visits = Visit.objects.filter(participant__study=study)
        
        if participant_id:
            visits = visits.filter(participant__participant_id=participant_id)
        
        if visit_number:
            visits = visits.filter(visit_number=visit_number)
        
        count = visits.count()
        
        if count == 0:
            self.stdout.write(self.style.WARNING('No visits found matching criteria'))
            return
        
        # Update visits
        updated_count = 0
        for visit in visits:
            old_status = visit.status
            visit.status = new_status
            
            # If marking as completed, set actual_date if not already set
            if new_status == 'completed' and not visit.actual_date:
                visit.actual_date = visit.scheduled_date
            
            try:
                visit.save()
                updated_count += 1
                self.stdout.write(
                    f'Updated visit {visit.visit_number} for participant {visit.participant.participant_id}: '
                    f'{old_status} -> {new_status}'
                )
            except ValidationError as e:
                self.stdout.write(self.style.ERROR(f'Error updating visit {visit.id}: {e}'))
        
        self.stdout.write(self.style.SUCCESS(
            f'\nSuccessfully updated {updated_count} out of {count} visits to status: {new_status}'
        ))

