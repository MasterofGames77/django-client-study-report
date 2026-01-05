"""
Filter classes for API filtering and searching
"""
import django_filters
from django.db import models
from .models import Study, Participant


class StudyFilter(django_filters.FilterSet):
    """
    Filter for Study model
    """
    status = django_filters.ChoiceFilter(choices=Study.STUDY_STATUS_CHOICES)
    start_date = django_filters.DateFilter(field_name='start_date', lookup_expr='gte')
    end_date = django_filters.DateFilter(field_name='end_date', lookup_expr='lte')
    start_date_range = django_filters.DateFromToRangeFilter(field_name='start_date')
    search = django_filters.CharFilter(method='filter_search')
    
    class Meta:
        model = Study
        fields = ['status', 'start_date', 'end_date']
    
    def filter_search(self, queryset, name, value):
        """
        Search across study_id, title, description, and protocol_number
        """
        return queryset.filter(
            models.Q(study_id__icontains=value) |
            models.Q(title__icontains=value) |
            models.Q(description__icontains=value) |
            models.Q(protocol_number__icontains=value)
        )


class ParticipantFilter(django_filters.FilterSet):
    """
    Filter for Participant model
    """
    study_id = django_filters.CharFilter(field_name='study__study_id', lookup_expr='exact')
    is_active = django_filters.BooleanFilter()
    gender = django_filters.ChoiceFilter(choices=Participant.GENDER_CHOICES)
    age_min = django_filters.NumberFilter(field_name='age', lookup_expr='gte')
    age_max = django_filters.NumberFilter(field_name='age', lookup_expr='lte')
    enrollment_date_from = django_filters.DateFilter(field_name='enrollment_date', lookup_expr='gte')
    enrollment_date_to = django_filters.DateFilter(field_name='enrollment_date', lookup_expr='lte')
    search = django_filters.CharFilter(method='filter_search')
    
    class Meta:
        model = Participant
        fields = ['study_id', 'is_active', 'gender', 'age_min', 'age_max']
    
    def filter_search(self, queryset, name, value):
        """
        Search by participant_id
        """
        return queryset.filter(participant_id__icontains=value)

