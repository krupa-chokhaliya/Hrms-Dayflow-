from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils import timezone

User = get_user_model()

class LeaveType(models.Model):
    """Leave types configuration"""
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    max_days_per_year = models.PositiveIntegerField(default=12)
    requires_approval = models.BooleanField(default=True)
    requires_documentation = models.BooleanField(default=False)
    is_paid = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'leaves_leavetype'
        verbose_name = 'Leave Type'
        verbose_name_plural = 'Leave Types'
        ordering = ['name']
    
    def __str__(self):
        return self.name

class LeaveBalance(models.Model):
    """Employee leave balance tracking"""
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leave_balances'
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.CASCADE,
        related_name='balances'
    )
    year = models.PositiveIntegerField()
    total_days = models.PositiveIntegerField(default=0)
    used_days = models.PositiveIntegerField(default=0)
    pending_days = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'leaves_leavebalance'
        verbose_name = 'Leave Balance'
        verbose_name_plural = 'Leave Balances'
        unique_together = ['employee', 'leave_type', 'year']
        indexes = [
            models.Index(fields=['employee', 'year']),
            models.Index(fields=['employee', 'leave_type', 'year']),
        ]
    
    @property
    def remaining_days(self):
        return self.total_days - self.used_days - self.pending_days
    
    @property
    def utilization_percentage(self):
        if self.total_days == 0:
            return 0
        return (self.used_days / self.total_days) * 100
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.leave_type.name} ({self.year})"

class Leave(models.Model):
    """Leave requests"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]
    
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leaves'
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.CASCADE,
        related_name='leaves'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    days_requested = models.PositiveIntegerField()
    reason = models.TextField()
    attachment = models.FileField(
        upload_to='leave_attachments/',
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leaves'
    )
    approved_at = models.DateTimeField(
        null=True,
        blank=True
    )
    rejection_reason = models.TextField(
        null=True,
        blank=True
    )
    emergency_contact = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Emergency contact during leave"
    )
    work_handover = models.TextField(
        null=True,
        blank=True,
        help_text="Work handover details"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'leaves_leave'
        verbose_name = 'Leave'
        verbose_name_plural = 'Leaves'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['employee', 'status']),
            models.Index(fields=['status']),
            models.Index(fields=['start_date', 'end_date']),
            models.Index(fields=['leave_type']),
            models.Index(fields=['employee', 'start_date', 'end_date']),
        ]
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.leave_type.name} ({self.get_status_display()})"
    
    @property
    def employee_name(self):
        return self.employee.full_name
    
    @property
    def is_approved(self):
        return self.status == 'approved'
    
    @property
    def is_pending(self):
        return self.status == 'pending'
    
    @property
    def is_rejected(self):
        return self.status == 'rejected'
    
    def clean(self):
        # Validate date range
        if self.start_date and self.end_date:
            if self.start_date > self.end_date:
                raise ValidationError('Start date cannot be after end date.')
            
            # Calculate days
            from datetime import date
            days = (self.end_date - self.start_date).days + 1
            self.days_requested = days
            
            # Check for overlapping leaves
            overlapping_leaves = Leave.objects.filter(
                employee=self.employee,
                status__in=['pending', 'approved'],
                start_date__lte=self.end_date,
                end_date__gte=self.start_date
            ).exclude(id=self.id)
            
            if overlapping_leaves.exists():
                raise ValidationError('You already have leave requested for this period.')
    
    def save(self, *args, **kwargs):
        # Calculate days if not set
        if self.start_date and self.end_date and not self.days_requested:
            from datetime import date
            self.days_requested = (self.end_date - self.start_date).days + 1
        
        super().save(*args, **kwargs)

class LeaveSettings(models.Model):
    """Global leave settings"""
    max_leave_days_per_year = models.PositiveIntegerField(default=21)
    max_consecutive_days = models.PositiveIntegerField(default=7)
    min_notice_days = models.PositiveIntegerField(default=3)
    auto_approve_below_days = models.PositiveIntegerField(default=2)
    require_documentation_above_days = models.PositiveIntegerField(default=3)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'leaves_settings'
        verbose_name = 'Leave Settings'
        verbose_name_plural = 'Leave Settings'
    
    def __str__(self):
        return f"Leave Settings (Updated: {self.updated_at.strftime('%Y-%m-%d')})"
