"""
DRF Serializers for Clinical Study API
"""
from rest_framework import serializers
from .models import Study, Participant, Visit, Measurement


class MeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Measurement
        fields = ['id', 'measurement_type', 'name', 'value', 'unit', 'text_value', 'recorded_at']


class VisitSerializer(serializers.ModelSerializer):
    measurements = MeasurementSerializer(many=True, read_only=True)
    participant_id = serializers.CharField(source='participant.participant_id', read_only=True)
    
    class Meta:
        model = Visit
        fields = ['id', 'participant_id', 'visit_number', 'visit_name', 'scheduled_date', 
                  'actual_date', 'status', 'notes', 'measurements', 'created_at']


class ParticipantSerializer(serializers.ModelSerializer):
    visits = VisitSerializer(many=True, read_only=True)
    study_id = serializers.CharField(source='study.study_id', read_only=True)
    visit_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Participant
        fields = ['id', 'study_id', 'participant_id', 'enrollment_date', 'age', 'gender', 
                  'is_active', 'dropout_date', 'dropout_reason', 'visit_count', 'visits', 
                  'created_at']
    
    def get_visit_count(self, obj):
        return obj.visits.count()


class StudySerializer(serializers.ModelSerializer):
    participants = ParticipantSerializer(many=True, read_only=True)
    participant_count = serializers.SerializerMethodField()
    active_participant_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Study
        fields = ['id', 'study_id', 'title', 'description', 'protocol_number', 'status', 
                  'start_date', 'end_date', 'participant_count', 'active_participant_count', 
                  'participants', 'created_at', 'updated_at']
    
    def get_participant_count(self, obj):
        return obj.participants.count()
    
    def get_active_participant_count(self, obj):
        return obj.participants.filter(is_active=True).count()


class StudyListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for study lists"""
    participant_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Study
        fields = ['id', 'study_id', 'title', 'status', 'start_date', 'end_date', 
                  'participant_count', 'created_at']
    
    def get_participant_count(self, obj):
        return obj.participants.count()

