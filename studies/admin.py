from django.contrib import admin
from .models import Study, Participant, Visit, Measurement


@admin.register(Study)
class StudyAdmin(admin.ModelAdmin):
    list_display = ['study_id', 'title', 'status', 'start_date', 'end_date', 'created_at']
    list_filter = ['status', 'start_date']
    search_fields = ['study_id', 'title', 'protocol_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ['participant_id', 'study', 'enrollment_date', 'age', 'gender', 'is_active']
    list_filter = ['study', 'is_active', 'gender']
    search_fields = ['participant_id', 'study__study_id']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ['participant', 'visit_number', 'visit_name', 'scheduled_date', 'actual_date', 'status']
    list_filter = ['status', 'scheduled_date', 'participant__study']
    search_fields = ['participant__participant_id', 'visit_name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
    list_display = ['visit', 'measurement_type', 'name', 'value', 'unit', 'recorded_at']
    list_filter = ['measurement_type', 'recorded_at']
    search_fields = ['name', 'visit__participant__participant_id']
    readonly_fields = ['created_at']

