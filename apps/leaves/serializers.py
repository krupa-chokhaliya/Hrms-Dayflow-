from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Leave, LeaveType, LeaveBalance, LeaveSettings

User = get_user_model()

class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = '__all__'

class LeaveBalanceSerializer(serializers.ModelSerializer):
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    remaining_days = serializers.ReadOnlyField()
    utilization_percentage = serializers.ReadOnlyField()
    
    class Meta:
        model = LeaveBalance
        fields = [
            'id', 'leave_type', 'leave_type_name', 'year',
            'total_days', 'used_days', 'pending_days',
            'remaining_days', 'utilization_percentage'
        ]

class LeaveSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id = serializers.CharField(source='employee.employee_id', read_only=True)
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    is_approved = serializers.ReadOnlyField()
    is_pending = serializers.ReadOnlyField()
    is_rejected = serializers.ReadOnlyField()
    
    class Meta:
        model = Leave
        fields = [
            'id', 'employee', 'employee_name', 'employee_id',
            'leave_type', 'leave_type_name', 'start_date',
            'end_date', 'days_requested', 'reason', 'attachment',
            'status', 'status_display', 'approved_by',
            'approved_by_name', 'approved_at', 'rejection_reason',
            'emergency_contact', 'work_handover',
            'is_approved', 'is_pending', 'is_rejected',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'days_requested', 'approved_by', 'approved_at',
            'rejection_reason', 'created_at', 'updated_at'
        ]
    
    def validate(self, data):
        """Cross-field validation"""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        leave_type = data.get('leave_type')
        
        if start_date and end_date:
            # Validate date range
            if start_date > end_date:
                raise serializers.ValidationError(
                    "Start date cannot be after end date."
                )
            
            # Calculate days
            from datetime import date
            days = (end_date - start_date).days + 1
            
            # Validate maximum consecutive days
            try:
                settings = LeaveSettings.objects.first()
                if settings and days > settings.max_consecutive_days:
                    raise serializers.ValidationError(
                        f"Maximum consecutive leave days is {settings.max_consecutive_days}."
                    )
            except:
                pass
            
            # Validate minimum notice period
            today = date.today()
            notice_days = (start_date - today).days
            try:
                settings = LeaveSettings.objects.first()
                if settings and notice_days < settings.min_notice_days:
                    raise serializers.ValidationError(
                        f"Minimum notice period is {settings.min_notice_days} days."
                    )
            except:
                pass
        
        return data

class LeaveRequestSerializer(serializers.ModelSerializer):
    """Serializer for creating leave requests"""
    class Meta:
        model = Leave
        fields = [
            'leave_type', 'start_date', 'end_date', 'reason',
            'attachment', 'emergency_contact', 'work_handover'
        ]
    
    def create(self, validated_data):
        employee = self.context['request'].user.employee
        
        # Calculate days
        from datetime import date
        start_date = validated_data['start_date']
        end_date = validated_data['end_date']
        days = (end_date - start_date).days + 1
        
        # Create leave request
        leave = Leave.objects.create(
            employee=employee,
            days_requested=days,
            **validated_data
        )
        
        # Update leave balance
        self.update_leave_balance(employee, validated_data['leave_type'], days, 'pending')
        
        return leave
    
    def update_leave_balance(self, employee, leave_type, days, action):
        """Update leave balance when leave is requested"""
        try:
            current_year = date.today().year
            balance, created = LeaveBalance.objects.get_or_create(
                employee=employee,
                leave_type=leave_type,
                year=current_year,
                defaults={
                    'total_days': leave_type.max_days_per_year
                }
            )
            
            if action == 'pending':
                balance.pending_days += days
            elif action == 'approved':
                balance.pending_days -= days
                balance.used_days += days
            elif action == 'rejected':
                balance.pending_days -= days
            elif action == 'cancelled':
                balance.pending_days -= days
            
            balance.save()
            
        except Exception as e:
            print(f"Error updating leave balance: {e}")

class LeaveApprovalSerializer(serializers.ModelSerializer):
    """Serializer for approving/rejecting leaves"""
    class Meta:
        model = Leave
        fields = ['status', 'rejection_reason']
    
    def update(self, instance, validated_data):
        old_status = instance.status
        new_status = validated_data.get('status')
        
        # Update leave status
        instance.status = new_status
        instance.approved_by = self.context['request'].user
        instance.approved_at = timezone.now()
        
        if new_status == 'rejected':
            instance.rejection_reason = validated_data.get('rejection_reason')
        
        instance.save()
        
        # Update leave balance
        if old_status == 'pending':
            days = instance.days_requested
            if new_status == 'approved':
                self.update_leave_balance(instance.employee, instance.leave_type, days, 'approved')
            elif new_status == 'rejected':
                self.update_leave_balance(instance.employee, instance.leave_type, days, 'rejected')
            elif new_status == 'cancelled':
                self.update_leave_balance(instance.employee, instance.leave_type, days, 'cancelled')
        
        return instance
    
    def update_leave_balance(self, employee, leave_type, days, action):
        """Update leave balance when leave is approved/rejected"""
        try:
            current_year = timezone.now().date().year
            balance = LeaveBalance.objects.get(
                employee=employee,
                leave_type=leave_type,
                year=current_year
            )
            
            if action == 'approved':
                balance.pending_days -= days
                balance.used_days += days
            elif action == 'rejected':
                balance.pending_days -= days
            elif action == 'cancelled':
                balance.pending_days -= days
            
            balance.save()
            
        except Exception as e:
            print(f"Error updating leave balance: {e}")

class LeaveSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveSettings
        fields = '__all__'

class LeaveSummarySerializer(serializers.Serializer):
    """Serializer for leave summary statistics"""
    total_requests = serializers.IntegerField(read_only=True)
    pending_requests = serializers.IntegerField(read_only=True)
    approved_requests = serializers.IntegerField(read_only=True)
    rejected_requests = serializers.IntegerField(read_only=True)
    cancelled_requests = serializers.IntegerField(read_only=True)
    total_leave_days = serializers.IntegerField(read_only=True)
    upcoming_leaves = serializers.ListField(read_only=True)
