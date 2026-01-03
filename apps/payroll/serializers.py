from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Payroll, PayrollSettings, SalarySlip, PayrollAudit

User = get_user_model()

class PayrollSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id = serializers.CharField(source='employee.employee_id', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    month_year_display = serializers.ReadOnlyField()
    is_paid = serializers.ReadOnlyField()
    
    class Meta:
        model = Payroll
        fields = [
            'id', 'employee', 'employee_name', 'employee_id',
            'month', 'year', 'month_year_display',
            'basic_salary', 'hra', 'da', 'special_allowance',
            'overtime', 'bonus', 'gross_salary',
            'pf_deduction', 'tax_deduction', 'professional_tax',
            'other_deductions', 'advance_deduction',
            'total_deductions', 'net_salary',
            'payment_date', 'status', 'status_display',
            'payment_method', 'payment_method_display',
            'bank_account', 'transaction_id',
            'working_days', 'present_days', 'leave_days',
            'absent_days', 'notes', 'is_paid',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'gross_salary', 'total_deductions',
            'net_salary', 'created_at', 'updated_at'
        ]
    
    def validate(self, data):
        """Cross-field validation"""
        month = data.get('month')
        year = data.get('year')
        
        if month and year:
            # Validate month range
            if month < 1 or month > 12:
                raise serializers.ValidationError("Month must be between 1 and 12.")
            
            # Validate year is not too far in past or future
            current_year = timezone.now().date().year
            if year < current_year - 1 or year > current_year + 1:
                raise serializers.ValidationError("Year is out of valid range.")
        
        # Validate salary components
        basic_salary = data.get('basic_salary', 0)
        if basic_salary < 0:
            raise serializers.ValidationError("Basic salary cannot be negative.")
        
        # Validate deductions don't exceed gross salary
        deductions = (
            data.get('pf_deduction', 0) + data.get('tax_deduction', 0) +
            data.get('professional_tax', 0) + data.get('other_deductions', 0) +
            data.get('advance_deduction', 0)
        )
        
        gross_salary = (
            basic_salary + data.get('hra', 0) + data.get('da', 0) +
            data.get('special_allowance', 0) + data.get('overtime', 0) +
            data.get('bonus', 0)
        )
        
        if deductions > gross_salary:
            raise serializers.ValidationError("Total deductions cannot exceed gross salary.")
        
        return data

class PayrollCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payroll records"""
    class Meta:
        model = Payroll
        fields = [
            'employee', 'month', 'year',
            'basic_salary', 'hra', 'da', 'special_allowance',
            'overtime', 'bonus', 'pf_deduction', 'tax_deduction',
            'professional_tax', 'other_deductions', 'advance_deduction',
            'payment_method', 'bank_account', 'working_days',
            'present_days', 'leave_days', 'absent_days', 'notes'
        ]
    
    def create(self, validated_data):
        payroll = Payroll.objects.create(**validated_data)
        
        # Generate salary slip
        self.generate_salary_slip(payroll)
        
        # Create audit log
        PayrollAudit.objects.create(
            payroll=payroll,
            action='created',
            new_values=validated_data,
            performed_by=self.context['request'].user
        )
        
        return payroll
    
    def generate_salary_slip(self, payroll):
        """Generate salary slip number"""
        slip_number = f"SLIP-{payroll.year}-{payroll.month:02d}-{payroll.employee.employee_id}"
        SalarySlip.objects.create(
            payroll=payroll,
            slip_number=slip_number
        )

class PayrollListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for payroll lists"""
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id = serializers.CharField(source='employee.employee_id', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    month_year_display = serializers.ReadOnlyField()
    
    class Meta:
        model = Payroll
        fields = [
            'id', 'employee_name', 'employee_id', 'month', 'year',
            'month_year_display', 'net_salary', 'status',
            'status_display', 'payment_date'
        ]

class PayrollUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating payroll records"""
    class Meta:
        model = Payroll
        fields = [
            'basic_salary', 'hra', 'da', 'special_allowance',
            'overtime', 'bonus', 'pf_deduction', 'tax_deduction',
            'professional_tax', 'other_deductions', 'advance_deduction',
            'payment_method', 'bank_account', 'transaction_id',
            'working_days', 'present_days', 'leave_days',
            'absent_days', 'notes'
        ]

class PayrollSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayrollSettings
        fields = '__all__'

class SalarySlipSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='payroll.employee.full_name', read_only=True)
    employee_id = serializers.CharField(source='payroll.employee.employee_id', read_only=True)
    month_year = serializers.SerializerMethodField()
    
    class Meta:
        model = SalarySlip
        fields = [
            'id', 'slip_number', 'payroll', 'employee_name',
            'employee_id', 'month_year', 'generated_date', 'file_path'
        ]
    
    def get_month_year(self, obj):
        return f"{obj.payroll.month:02d}/{obj.payroll.year}"

class PayrollAuditSerializer(serializers.ModelSerializer):
    performed_by_name = serializers.CharField(source='performed_by.get_full_name', read_only=True)
    
    class Meta:
        model = PayrollAudit
        fields = [
            'id', 'payroll', 'action', 'old_values',
            'new_values', 'performed_by', 'performed_by_name',
            'ip_address', 'user_agent', 'created_at'
        ]

class PayrollSummarySerializer(serializers.Serializer):
    """Serializer for payroll summary statistics"""
    total_payroll = serializers.DecimalField(read_only=True, max_digits=12, decimal_places=2)
    total_employees = serializers.IntegerField(read_only=True)
    processed_payroll = serializers.DecimalField(read_only=True, max_digits=12, decimal_places=2)
    pending_payroll = serializers.DecimalField(read_only=True, max_digits=12, decimal_places=2)
    average_salary = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    highest_salary = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    lowest_salary = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)

class PayrollProcessSerializer(serializers.Serializer):
    """Serializer for bulk payroll processing"""
    month = serializers.IntegerField(min_value=1, max_value=12)
    year = serializers.IntegerField()
    employees = serializers.ListField(child=serializers.IntegerField())
    
    def validate_employees(self, value):
        if not value:
            raise serializers.ValidationError("At least one employee must be selected.")
        return value
