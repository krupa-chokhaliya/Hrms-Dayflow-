from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
import re

User = get_user_model()

class Employee(models.Model):
    EMPLOYMENT_TYPES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('intern', 'Intern'),
    ]
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    
    MARITAL_STATUS_CHOICES = [
        ('single', 'Single'),
        ('married', 'Married'),
        ('divorced', 'Divorced'),
        ('widowed', 'Widowed'),
    ]
    
    # Validators
    employee_id_validator = RegexValidator(
        regex=r'^EMP\d{4,6}$',
        message='Employee ID must be in format EMP followed by 4-6 digits (e.g., EMP0001).'
    )
    
    phone_validator = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message='Enter a valid phone number.'
    )
    
    # Basic Information
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='employee',
        help_text="Linked user account"
    )
    employee_id = models.CharField(
        max_length=20, 
        unique=True, 
        validators=[employee_id_validator],
        help_text="Unique employee identifier (e.g., EMP0001)"
    )
    department = models.CharField(
        max_length=50,
        help_text="Department name"
    )
    position = models.CharField(
        max_length=100,
        help_text="Job position/title"
    )
    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_TYPES,
        default='full_time',
        help_text="Type of employment"
    )
    
    # Personal Information
    date_of_birth = models.DateField(
        null=True, 
        blank=True,
        help_text="Date of birth"
    )
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        null=True,
        blank=True,
        help_text="Gender"
    )
    marital_status = models.CharField(
        max_length=20,
        choices=MARITAL_STATUS_CHOICES,
        null=True,
        blank=True,
        help_text="Marital status"
    )
    
    # Contact Information
    phone = models.CharField(
        max_length=20,
        validators=[phone_validator],
        null=True,
        blank=True,
        help_text="Contact phone number"
    )
    address = models.TextField(
        null=True,
        blank=True,
        help_text="Residential address"
    )
    emergency_contact_name = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Emergency contact person"
    )
    emergency_contact_phone = models.CharField(
        max_length=20,
        validators=[phone_validator],
        null=True,
        blank=True,
        help_text="Emergency contact phone"
    )
    
    # Employment Details
    hire_date = models.DateField(
        help_text="Date of joining the company"
    )
    salary = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="Monthly salary"
    )
    work_location = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Work location"
    )
    manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subordinates',
        help_text="Reporting manager"
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        help_text="Whether the employee is currently active"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'employees_employee'
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'
        ordering = ['-hire_date']
        indexes = [
            models.Index(fields=['employee_id']),
            models.Index(fields=['department']),
            models.Index(fields=['employment_type']),
            models.Index(fields=['is_active']),
            models.Index(fields=['hire_date']),
            models.Index(fields=['employee_id', 'department']),
        ]
    
    def __str__(self):
        return f"{self.employee_id} - {self.user.full_name}"
    
    @property
    def full_name(self):
        return self.user.full_name
    
    @property
    def email(self):
        return self.user.email
    
    @property
    def years_of_service(self):
        from datetime import date
        return (date.today() - self.hire_date).days // 365
    
    def clean(self):
        # Custom validation
        if self.manager and self.manager.id == self.id:
            raise ValidationError('An employee cannot be their own manager.')
        
        if self.date_of_birth:
            from datetime import date
            age = (date.today() - self.date_of_birth).days // 365
            if age < 18 or age > 70:
                raise ValidationError('Employee age should be between 18 and 70 years.')
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
