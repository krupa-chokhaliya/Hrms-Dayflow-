from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils import timezone
from datetime import time

User = get_user_model()

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('half_day', 'Half Day'),
        ('leave', 'On Leave'),
    ]
    
    # Validators
    phone_validator = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message='Enter a valid phone number.'
    )
    
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='attendances',
        help_text="Employee record"
    )
    date = models.DateField(
        help_text="Attendance date"
    )
    check_in = models.TimeField(
        null=True,
        blank=True,
        help_text="Check-in time"
    )
    check_out = models.TimeField(
        null=True,
        blank=True,
        help_text="Check-out time"
    )
    total_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Total working hours"
    )
    location = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        help_text="Check-in location"
    )
    check_in_location = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        help_text="Check-in location details"
    )
    check_out_location = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        help_text="Check-out location details"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='present',
        help_text="Attendance status"
    )
    notes = models.TextField(
        null=True,
        blank=True,
        help_text="Additional notes"
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_attendances',
        help_text="Manager who approved this record"
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Approval timestamp"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'attendance_attendance'
        verbose_name = 'Attendance'
        verbose_name_plural = 'Attendances'
        ordering = ['-date', '-check_in']
        unique_together = ['employee', 'date']
        indexes = [
            models.Index(fields=['employee', 'date']),
            models.Index(fields=['date']),
            models.Index(fields=['status']),
            models.Index(fields=['employee', 'date', 'status']),
        ]
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.date} ({self.get_status_display()})"
    
    @property
    def employee_name(self):
        return self.employee.full_name
    
    @property
    def is_late(self):
        if self.check_in:
            check_in_time = timezone.datetime.combine(self.date, self.check_in)
            standard_time = timezone.datetime.combine(self.date, timezone.time(9, 0))  # 9:00 AM
            return check_in_time > standard_time
        return False
    
    def save(self, *args, **kwargs):
        # Calculate total hours if check-in and check-out are available
        if self.check_in and self.check_out:
            check_in_datetime = timezone.datetime.combine(self.date, self.check_in)
            check_out_datetime = timezone.datetime.combine(self.date, self.check_out)
            
            # Handle overnight shifts
            if check_out_datetime < check_in_datetime:
                check_out_datetime += timezone.timedelta(days=1)
            
            time_diff = check_out_datetime - check_in_datetime
            self.total_hours = time_diff.total_seconds() / 3600
        
        # Auto-set status based on check-in time
        if self.check_in and not self.status:
            if self.is_late:
                self.status = 'late'
            else:
                self.status = 'present'
        
        super().save(*args, **kwargs)

class AttendanceSettings(models.Model):
    """Global attendance settings"""
    working_hours_start = models.TimeField(
        default=time(9, 0),
        help_text="Standard working hours start time"
    )
    working_hours_end = models.TimeField(
        default=time(17, 0),
        help_text="Standard working hours end time"
    )
    late_threshold_minutes = models.PositiveIntegerField(
        default=15,
        help_text="Minutes after start time to mark as late"
    )
    half_day_threshold_hours = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=4.0,
        help_text="Minimum hours to count as half day"
    )
    auto_approve_check_in = models.BooleanField(
        default=True,
        help_text="Automatically approve check-ins"
    )
    require_location = models.BooleanField(
        default=False,
        help_text="Require location for check-in"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'attendance_settings'
        verbose_name = 'Attendance Settings'
        verbose_name_plural = 'Attendance Settings'
    
    def __str__(self):
        return f"Settings (Updated: {self.updated_at.strftime('%Y-%m-%d')})"
