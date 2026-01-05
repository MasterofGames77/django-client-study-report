"""
Clinical Study Data Models
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Study(models.Model):
    """Represents a clinical study/trial"""
    STUDY_STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('recruiting', 'Recruiting'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('terminated', 'Terminated'),
    ]
    
    study_id = models.CharField(max_length=50, unique=True, db_index=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    protocol_number = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STUDY_STATUS_CHOICES, default='planning')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'Studies'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.study_id}: {self.title}"


class Participant(models.Model):
    """Represents a participant in a clinical study"""
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
        ('U', 'Unknown'),
    ]
    
    study = models.ForeignKey(Study, on_delete=models.CASCADE, related_name='participants')
    participant_id = models.CharField(max_length=50, db_index=True)
    enrollment_date = models.DateField()
    age = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(120)])
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    is_active = models.BooleanField(default=True)
    dropout_date = models.DateField(null=True, blank=True)
    dropout_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['study', 'participant_id']
        ordering = ['participant_id']
        indexes = [
            models.Index(fields=['study', 'participant_id']),
            models.Index(fields=['study', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.participant_id} ({self.study.study_id})"


class Visit(models.Model):
    """Represents a study visit for a participant"""
    VISIT_STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('missed', 'Missed'),
        ('cancelled', 'Cancelled'),
    ]
    
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, related_name='visits')
    visit_number = models.IntegerField(validators=[MinValueValidator(1)])
    visit_name = models.CharField(max_length=100)
    scheduled_date = models.DateField()
    actual_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=VISIT_STATUS_CHOICES, default='scheduled')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['participant', 'visit_number']
        ordering = ['participant', 'visit_number']
        indexes = [
            models.Index(fields=['participant', 'visit_number']),
            models.Index(fields=['scheduled_date']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.participant.participant_id} - Visit {self.visit_number}"


class Measurement(models.Model):
    """Represents a measurement taken during a visit"""
    MEASUREMENT_TYPES = [
        ('vital_signs', 'Vital Signs'),
        ('lab_result', 'Lab Result'),
        ('adverse_event', 'Adverse Event'),
        ('medication', 'Medication'),
        ('questionnaire', 'Questionnaire'),
        ('other', 'Other'),
    ]
    
    visit = models.ForeignKey(Visit, on_delete=models.CASCADE, related_name='measurements')
    measurement_type = models.CharField(max_length=50, choices=MEASUREMENT_TYPES)
    name = models.CharField(max_length=200)
    value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    text_value = models.TextField(blank=True)
    recorded_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['visit', 'recorded_at']
        indexes = [
            models.Index(fields=['visit', 'measurement_type']),
            models.Index(fields=['measurement_type']),
        ]
    
    def __str__(self):
        return f"{self.visit} - {self.name}"

