"""
API Views for Clinical Study Reporting
"""
from django.db.models import Q, Count, Avg, Max, Min
from django.utils.dateparse import parse_date
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Study, Participant, Visit, Measurement
from .serializers import (
    StudySerializer, StudyListSerializer, ParticipantSerializer, 
    VisitSerializer, MeasurementSerializer
)
from .filters import StudyFilter, ParticipantFilter
from .utils import export_study_report_to_csv, export_custom_report_to_csv


class StudyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing studies
    
    Filtering:
    - status: Filter by study status (planning, recruiting, active, completed, terminated)
    - start_date: Filter studies starting from this date (YYYY-MM-DD)
    - end_date: Filter studies ending before this date (YYYY-MM-DD)
    - start_date_range: Filter by date range (start_date_after, start_date_before)
    - search: Search across study_id, title, description, protocol_number
    
    Ordering:
    - Order by: created_at, start_date, end_date, study_id, title
    - Use ?ordering=field_name or ?ordering=-field_name for descending
    """
    queryset = Study.objects.all().prefetch_related('participants')
    serializer_class = StudySerializer
    filterset_class = StudyFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['study_id', 'title', 'description', 'protocol_number']
    ordering_fields = ['created_at', 'start_date', 'end_date', 'study_id', 'title']
    ordering = ['-created_at']  # Default ordering
    
    def get_serializer_class(self):
        if self.action == 'list':
            return StudyListSerializer
        return StudySerializer


class ParticipantViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing participants
    
    Filtering:
    - study_id: Filter by study ID
    - is_active: Filter by active status (true/false)
    - gender: Filter by gender (M, F, O, U)
    - age_min: Minimum age
    - age_max: Maximum age
    - enrollment_date_from: Enrollment date from (YYYY-MM-DD)
    - enrollment_date_to: Enrollment date to (YYYY-MM-DD)
    - search: Search by participant_id
    
    Ordering:
    - Order by: participant_id, enrollment_date, age, created_at
    - Use ?ordering=field_name or ?ordering=-field_name for descending
    """
    queryset = Participant.objects.select_related('study').prefetch_related('visits')
    serializer_class = ParticipantSerializer
    filterset_class = ParticipantFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['participant_id']
    ordering_fields = ['participant_id', 'enrollment_date', 'age', 'created_at']
    ordering = ['participant_id']  # Default ordering


class ReportViewSet(viewsets.ViewSet):
    """
    ViewSet for generating clinical study reports
    """
    # Empty queryset required for ViewSet registration
    queryset = Study.objects.none()
    
    @action(detail=False, methods=['get'], url_path=r'study/(?P<study_id>[^/]+)')
    def study_report(self, request, study_id=None):
        """
        Generate a comprehensive report for a specific study
        
        Query parameters:
        - export: Output format - 'json' (default) or 'csv'
        - format: Also supported for backward compatibility (use 'export' to avoid DRF conflicts)
        """
        try:
            study = Study.objects.prefetch_related(
                'participants__visits__measurements'
            ).get(study_id=study_id)
        except Study.DoesNotExist:
            return Response(
                {'error': f'Study {study_id} not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate statistics
        participants = study.participants.all()
        total_participants = participants.count()
        active_participants = participants.filter(is_active=True).count()
        
        visits = Visit.objects.filter(participant__study=study)
        total_visits = visits.count()
        completed_visits = visits.filter(status='completed').count()
        
        measurements = Measurement.objects.filter(visit__participant__study=study)
        
        # Age statistics
        age_stats = participants.aggregate(
            avg_age=Avg('age'),
            min_age=Min('age'),
            max_age=Max('age')
        )
        
        # Gender distribution
        gender_dist = participants.values('gender').annotate(count=Count('id'))
        
        # Visit status distribution
        visit_status_dist = visits.values('status').annotate(count=Count('id'))
        
        # Measurement type distribution
        measurement_type_dist = measurements.values('measurement_type').annotate(
            count=Count('id')
        )
        
        report = {
            'study': {
                'study_id': study.study_id,
                'title': study.title,
                'status': study.status,
                'start_date': study.start_date,
                'end_date': study.end_date,
            },
            'participants': {
                'total': total_participants,
                'active': active_participants,
                'dropouts': total_participants - active_participants,
                'age_statistics': age_stats,
                'gender_distribution': list(gender_dist),
            },
            'visits': {
                'total': total_visits,
                'completed': completed_visits,
                'completion_rate': round(completed_visits / total_visits * 100, 2) if total_visits > 0 else 0,
                'status_distribution': list(visit_status_dist),
            },
            'measurements': {
                'total': measurements.count(),
                'type_distribution': list(measurement_type_dist),
            },
        }
        
        # Check if CSV export is requested
        # Use 'export' instead of 'format' to avoid DRF content negotiation conflicts
        output_format = request.query_params.get('export', request.query_params.get('format', 'json')).lower()
        if output_format == 'csv':
            return export_study_report_to_csv(report, study_id)
        
        return Response(report)
    
    @action(detail=False, methods=['get'], url_path=r'participant/(?P<participant_id>[^/]+)')
    def participant_report(self, request, participant_id=None):
        """
        Generate a report for a specific participant
        """
        study_id = request.query_params.get('study_id', None)
        
        try:
            if study_id:
                participant = Participant.objects.select_related('study').prefetch_related(
                    'visits__measurements'
                ).get(participant_id=participant_id, study__study_id=study_id)
            else:
                participant = Participant.objects.select_related('study').prefetch_related(
                    'visits__measurements'
                ).get(participant_id=participant_id)
        except Participant.DoesNotExist:
            return Response(
                {'error': f'Participant {participant_id} not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        visits = participant.visits.all()
        measurements = Measurement.objects.filter(visit__participant=participant)
        
        report = {
            'participant': {
                'participant_id': participant.participant_id,
                'study_id': participant.study.study_id,
                'enrollment_date': participant.enrollment_date,
                'age': participant.age,
                'gender': participant.gender,
                'is_active': participant.is_active,
            },
            'visits': {
                'total': visits.count(),
                'completed': visits.filter(status='completed').count(),
                'scheduled': visits.filter(status='scheduled').count(),
                'missed': visits.filter(status='missed').count(),
            },
            'measurements': {
                'total': measurements.count(),
            },
            'visit_details': VisitSerializer(visits, many=True).data,
        }
        
        return Response(report)
    
    @action(detail=False, methods=['get'], url_path='custom')
    def custom_report(self, request):
        """
        Generate a custom report with configurable parameters
        Query parameters:
        - study_id: Filter by study
        - start_date: Filter visits from this date (YYYY-MM-DD)
        - end_date: Filter visits up to this date (YYYY-MM-DD)
        - include_measurements: Include measurement data (true/false)
        - export: Output format (json/csv) - default is json
        - format: Also supported for backward compatibility (use 'export' to avoid DRF conflicts)
        """
        study_id = request.query_params.get('study_id', None)
        start_date = request.query_params.get('start_date', None)
        end_date = request.query_params.get('end_date', None)
        include_measurements = request.query_params.get('include_measurements', 'false').lower() == 'true'
        # Use 'export' instead of 'format' to avoid DRF content negotiation conflicts
        output_format = request.query_params.get('export', request.query_params.get('format', 'json')).lower()
        
        # Build queryset
        visits = Visit.objects.select_related('participant__study', 'participant')
        
        if study_id:
            visits = visits.filter(participant__study__study_id=study_id)
        
        if start_date:
            try:
                start_date_parsed = parse_date(start_date)
                if start_date_parsed:
                    visits = visits.filter(scheduled_date__gte=start_date_parsed)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_date_parsed = parse_date(end_date)
                if end_date_parsed:
                    visits = visits.filter(scheduled_date__lte=end_date_parsed)
            except ValueError:
                pass
        
        # Get visit data
        visit_data = []
        # For CSV, don't limit; for JSON, limit to prevent huge responses
        visit_limit = None if output_format == 'csv' else 1000
        for visit in visits[:visit_limit] if visit_limit else visits:
            visit_info = {
                'visit_id': visit.id,
                'participant_id': visit.participant.participant_id,
                'study_id': visit.participant.study.study_id,
                'visit_number': visit.visit_number,
                'visit_name': visit.visit_name,
                'scheduled_date': visit.scheduled_date,
                'actual_date': visit.actual_date,
                'status': visit.status,
            }
            
            if include_measurements:
                measurements = visit.measurements.all()
                visit_info['measurements'] = [
                    {
                        'type': m.measurement_type,
                        'name': m.name,
                        'value': str(m.value) if m.value else None,
                        'unit': m.unit,
                        'text_value': m.text_value,
                    }
                    for m in measurements
                ]
            
            visit_data.append(visit_info)
        
        # Check if CSV export is requested
        if output_format == 'csv':
            filters = {
                'study_id': study_id,
                'start_date': start_date,
                'end_date': end_date,
                'include_measurements': include_measurements,
            }
            return export_custom_report_to_csv(visit_data, filters)
        
        report = {
            'filters': {
                'study_id': study_id,
                'start_date': start_date,
                'end_date': end_date,
                'include_measurements': include_measurements,
            },
            'total_visits': visits.count(),
            'visits': visit_data,
        }
        
        return Response(report)

