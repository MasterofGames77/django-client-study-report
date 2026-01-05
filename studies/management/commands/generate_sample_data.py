"""
Management command to generate sample clinical study data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random
from studies.models import Study, Participant, Visit, Measurement


class Command(BaseCommand):
    help = 'Generate sample clinical study data for testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--studies',
            type=int,
            default=3,
            help='Number of studies to create',
        )
        parser.add_argument(
            '--participants',
            type=int,
            default=50,
            help='Number of participants per study',
        )

    def handle(self, *args, **options):
        num_studies = options['studies']
        num_participants = options['participants']
        
        self.stdout.write(f'Generating {num_studies} studies with {num_participants} participants each...')
        
        study_titles = [
            'Phase III Hypertension Treatment Study',
            'Diabetes Management Clinical Trial',
            'Cardiovascular Health Assessment',
            'Respiratory Function Study',
            'Neurological Disorder Research',
        ]
        
        statuses = ['planning', 'recruiting', 'active', 'completed']
        
        for i in range(num_studies):
            study_id = f'STUDY-{str(i+1).zfill(3)}'
            title = random.choice(study_titles) if i < len(study_titles) else f'Clinical Study {i+1}'
            status = random.choice(statuses)
            
            start_date = date.today() - timedelta(days=random.randint(30, 365))
            end_date = start_date + timedelta(days=random.randint(180, 730)) if status in ['active', 'completed'] else None
            
            study, created = Study.objects.get_or_create(
                study_id=study_id,
                defaults={
                    'title': title,
                    'description': f'Clinical study for {title}',
                    'protocol_number': f'PROT-{str(i+1).zfill(4)}',
                    'status': status,
                    'start_date': start_date,
                    'end_date': end_date,
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created study: {study.study_id}'))
            else:
                self.stdout.write(f'Study {study.study_id} already exists, skipping...')
                continue
            
            # Create participants
            for j in range(num_participants):
                participant_id = f'P{str(j+1).zfill(4)}'
                enrollment_date = start_date + timedelta(days=random.randint(0, 90))
                
                participant = Participant.objects.create(
                    study=study,
                    participant_id=participant_id,
                    enrollment_date=enrollment_date,
                    age=random.randint(18, 80),
                    gender=random.choice(['M', 'F', 'O']),
                    is_active=random.choice([True, True, True, False]),  # 75% active
                )
                
                # Create visits
                num_visits = random.randint(3, 12)
                visit_names = [
                    'Screening', 'Baseline', 'Week 2', 'Week 4', 'Week 8', 
                    'Week 12', 'Week 16', 'Week 24', 'Week 32', 'Week 40', 
                    'Week 48', 'Follow-up'
                ]
                
                for k in range(num_visits):
                    visit_date = enrollment_date + timedelta(days=k * 14 + random.randint(-2, 2))
                    visit_status = random.choice(['completed', 'completed', 'completed', 'scheduled', 'missed'])
                    
                    visit = Visit.objects.create(
                        participant=participant,
                        visit_number=k + 1,
                        visit_name=visit_names[k] if k < len(visit_names) else f'Visit {k+1}',
                        scheduled_date=visit_date,
                        actual_date=visit_date if visit_status == 'completed' else None,
                        status=visit_status,
                    )
                    
                    # Create measurements for completed visits
                    if visit_status == 'completed':
                        # Vital signs
                        Measurement.objects.create(
                            visit=visit,
                            measurement_type='vital_signs',
                            name='Blood Pressure - Systolic',
                            value=random.randint(100, 160),
                            unit='mmHg',
                        )
                        Measurement.objects.create(
                            visit=visit,
                            measurement_type='vital_signs',
                            name='Blood Pressure - Diastolic',
                            value=random.randint(60, 100),
                            unit='mmHg',
                        )
                        Measurement.objects.create(
                            visit=visit,
                            measurement_type='vital_signs',
                            name='Heart Rate',
                            value=random.randint(60, 100),
                            unit='bpm',
                        )
                        Measurement.objects.create(
                            visit=visit,
                            measurement_type='vital_signs',
                            name='Weight',
                            value=round(random.uniform(50, 120), 2),
                            unit='kg',
                        )
                        
                        # Lab results (occasionally)
                        if random.random() < 0.3:
                            Measurement.objects.create(
                                visit=visit,
                                measurement_type='lab_result',
                                name='Glucose Level',
                                value=round(random.uniform(70, 140), 2),
                                unit='mg/dL',
                            )
                        
                        # Adverse events (rarely)
                        if random.random() < 0.1:
                            Measurement.objects.create(
                                visit=visit,
                                measurement_type='adverse_event',
                                name='Adverse Event',
                                text_value=random.choice([
                                    'Mild headache',
                                    'Nausea',
                                    'Dizziness',
                                    'Fatigue',
                                ]),
                            )
            
            self.stdout.write(self.style.SUCCESS(
                f'  Created {num_participants} participants with visits and measurements for {study.study_id}'
            ))
        
        self.stdout.write(self.style.SUCCESS('\nSample data generation complete!'))

