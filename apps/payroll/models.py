from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils import timezone

User = get_user_model()

class Payroll(models.Model):
    """Payroll records for employees"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('bank_transfer', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('cheque', 'Cheque'),
    ]
    
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='payrolls'
    )
    month = models.PositiveIntegerField()
    year = models.PositiveIntegerField()
    
    # Salary components
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    hra = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    da = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    special_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    overtime = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Calculated fields
    gross_salary = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Deductions
    pf_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    professional_tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    advance_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Calculated fields
    total_deductions = models.DecimalField(max_digits=10, decimal_places=2)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Payment details
    payment_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True)
    bank_account = models.CharField(max_length=50, blank=True)
    transaction_id = models.CharField(max_length=100, blank=True)
    
    # Additional information
    working_days = models.PositiveIntegerField(default=0)
    present_days = models.PositiveIntegerField(default=0)
    leave_days = models.PositiveIntegerField(default=0)
    absent_days = models.PositiveIntegerField(default=0)
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payroll_payroll'
        verbose_name = 'Payroll'
        verbose_name_plural = 'Payrolls'
        ordering = ['-year', '-month']
        unique_together = ['employee', 'month', 'year']
        indexes = [
            models.Index(fields=['employee', 'year', 'month']),
            models.Index(fields=['month', 'year']),
            models.Index(fields=['status']),
            models.Index(fields=['payment_date']),
        ]
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.month}/{self.year} ({self.get_status_display()})"
    
    @property
    def employee_name(self):
        return self.employee.full_name
    
    @property
    def is_paid(self):
        return self.status == 'paid'
    
    @property
    def month_year_display(self):
        return f"{self.month:02d}/{self.year}"
    
    def save(self, *args, **kwargs):
        # Calculate totals
        self.gross_salary = (
            self.basic_salary + self.hra + self.da + 
            self.special_allowance + self.overtime + self.bonus
        )
        
        self.total_deductions = (
            self.pf_deduction + self.tax_deduction + 
            self.professional_tax + self.other_deductions + self.advance_deduction
        )
        
        self.net_salary = self.gross_salary - self.total_deductions
        
        super().save(*args, **kwargs)

class PayrollSettings(models.Model):
    """Global payroll settings"""
    pf_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=12.0)
    professional_tax = models.DecimalField(max_digits=10, decimal_places=2, default=200.0)
    tax_slab_start = models.DecimalField(max_digits=10, decimal_places=2, default=250000.0)
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=5.0)
    overtime_rate = models.DecimalField(max_digits=5, decimal_places=2, default=1.5)
    processing_day = models.PositiveIntegerField(default=1, help_text="Day of month to process payroll")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payroll_settings'
        verbose_name = 'Payroll Settings'
        verbose_name_plural = 'Payroll Settings'
    
    def __str__(self):
        return f"Payroll Settings (Updated: {self.updated_at.strftime('%Y-%m-%d')})"

class SalarySlip(models.Model):
    """Generated salary slips"""
    payroll = models.OneToOneField(
        Payroll,
        on_delete=models.CASCADE,
        related_name='salary_slip'
    )
    slip_number = models.CharField(max_length=50, unique=True)
    generated_date = models.DateTimeField(auto_now_add=True)
    file_path = models.CharField(max_length=255, blank=True)
    
    class Meta:
        db_table = 'payroll_salaryslip'
        verbose_name = 'Salary Slip'
        verbose_name_plural = 'Salary Slips'
        ordering = ['-generated_date']
    
    def __str__(self):
        return f"Slip {self.slip_number} - {self.payroll.employee.employee_id}"

class PayrollAudit(models.Model):
    """Payroll audit trail"""
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('processed', 'Processed'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]
    
    payroll = models.ForeignKey(
        Payroll,
        on_delete=models.CASCADE,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    old_values = models.JSONField(null=True, blank=True)
    new_values = models.JSONField(null=True, blank=True)
    performed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='payroll_audits'
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'payroll_audit'
        verbose_name = 'Payroll Audit'
        verbose_name_plural = 'Payroll Audits'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.payroll} - {self.action} by {self.performed_by}"
