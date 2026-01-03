from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone as tz
from datetime import datetime, timedelta
import logging

from .models import Attendance, AttendanceSettings

User = get_user_model()

class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id = serializers.CharField(source='employee.employee_id', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_late = serializers.ReadOnlyField()
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'employee', 'employee_name', 'employee_id', 'date',
            'check_in', 'check_out', 'total_hours', 'location',
            'check_in_location', 'check_out_location', 'status',
            'status_display', 'is_late', 'notes', 'approved_by',
            'approved_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_late']
    
    def validate(self, data):
        """Cross-field validation"""
        check_in = data.get('check_in')
        check_out = data.get('check_out')
        
        if check_in and check_out:
            if check_out < check_in:
                raise serializers.ValidationError(
                    "Check-out time cannot be earlier than check-in time."
                )
        
        # Validate date is not in future
        if 'date' in data:
            from datetime import date
            if data['date'] > date.today():
                raise serializers.ValidationError(
                    "Attendance date cannot be in the future."
                )
        
        return data

class AttendanceCheckInSerializer(serializers.ModelSerializer):
    """Serializer for check-in action"""
    class Meta:
        model = Attendance
        fields = ['location', 'notes']
    
    def create(self, validated_data):
        employee = self.context['request'].user.employee
        
        # Check if already checked in today
        today = timezone.now().date()
        existing_attendance = Attendance.objects.filter(
            employee=employee,
            date=today
        ).first()
        
        if existing_attendance and existing_attendance.check_in:
            raise serializers.ValidationError(
                "You have already checked in today."
            )
        
        # Create or update attendance record
        attendance, created = Attendance.objects.update_or_create(
            employee=employee,
            date=today,
            defaults={
                'check_in': timezone.now().time(),
                'status': 'present',
                **validated_data
            }
        )
        
        if not created:
            attendance.check_in = timezone.now().time()
            attendance.status = 'present'
            attendance.location = validated_data.get('location')
            attendance.notes = validated_data.get('notes')
            attendance.save()
        
        return attendance

class AttendanceCheckOutSerializer(serializers.ModelSerializer):
    """Serializer for check-out action"""
    class Meta:
        model = Attendance
        fields = ['location', 'notes']
    
    def update(self, instance, validated_data):
        if instance.check_out:
            raise serializers.ValidationError(
                "You have already checked out today."
            )
        
        instance.check_out = timezone.now().time()
        instance.check_out_location = validated_data.get('location')
        if validated_data.get('notes'):
            instance.notes = validated_data['notes']
        
        instance.save()
        return instance

class AttendanceListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for attendance lists"""
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id = serializers.CharField(source='employee.employee_id', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'employee_name', 'employee_id', 'date',
            'check_in', 'check_out', 'total_hours',
            'status', 'status_display'
        ]

class AttendanceSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceSettings
        fields = '__all__'

class AttendanceSummarySerializer(serializers.Serializer):
    """Serializer for attendance summary statistics"""
    total_days = serializers.IntegerField(read_only=True)
    present_days = serializers.IntegerField(read_only=True)
    absent_days = serializers.IntegerField(read_only=True)
    late_days = serializers.IntegerField(read_only=True)
    half_days = serializers.IntegerField(read_only=True)
    leave_days = serializers.IntegerField(read_only=True)
    total_hours = serializers.DecimalField(read_only=True, max_digits=6, decimal_places=2)
    average_hours = serializers.DecimalField(read_only=True, max_digits=4, decimal_places=2)
    attendance_rate = serializers.DecimalField(read_only=True, max_digits=5, decimal_places=2)
