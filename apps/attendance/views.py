from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone as tz
from datetime import datetime, timedelta
import logging

from .models import Attendance, AttendanceSettings
from .serializers import (
    AttendanceSerializer,
    AttendanceCheckInSerializer,
    AttendanceCheckOutSerializer,
    AttendanceListSerializer,
    AttendanceSettingsSerializer,
    AttendanceSummarySerializer
)

# Import timezone for use in serializers
from django.utils import timezone as tz

logger = logging.getLogger('dayflow')

class AttendanceListCreateView(generics.ListCreateAPIView):
    queryset = Attendance.objects.select_related('employee', 'approved_by').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'status', 'date']
    search_fields = [
        'employee__user__first_name', 'employee__user__last_name',
        'employee__employee_id', 'location', 'notes'
    ]
    ordering_fields = ['date', 'check_in', 'employee__employee_id']
    ordering = ['-date', '-check_in']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AttendanceSerializer
        return AttendanceListSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Employees can only see their own attendance
        if user.role == 'employee':
            queryset = queryset.filter(employee=user.employee)
        # Admins can see all attendance
        elif user.role == 'admin':
            employee_id = self.request.query_params.get('employee_id')
            if employee_id:
                queryset = queryset.filter(employee_id=employee_id)
        
        return queryset

class AttendanceDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Attendance.objects.select_related('employee', 'approved_by').all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AttendanceSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Employees can only see their own attendance
        if user.role == 'employee':
            queryset = queryset.filter(employee=user.employee)
        
        return queryset

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_in(request):
    """Check-in endpoint"""
    try:
        serializer = AttendanceCheckInSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            attendance = serializer.save()
            logger.info(f"Employee {attendance.employee.employee_id} checked in at {attendance.check_in}")
            
            return Response({
                'success': True,
                'message': 'Check-in successful',
                'attendance': AttendanceSerializer(attendance).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Check-in error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Check-in failed. Please try again.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_out(request):
    """Check-out endpoint"""
    try:
        employee = request.user.employee
        today = timezone.now().date()
        
        # Get today's attendance record
        attendance = Attendance.objects.filter(
            employee=employee,
            date=today
        ).first()
        
        if not attendance or not attendance.check_in:
            return Response({
                'success': False,
                'message': 'You must check in first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if attendance.check_out:
            return Response({
                'success': False,
                'message': 'You have already checked out today.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = AttendanceCheckOutSerializer(
            attendance,
            data=request.data,
            partial=True
        )
        
        if serializer.is_valid():
            updated_attendance = serializer.save()
            logger.info(f"Employee {updated_attendance.employee.employee_id} checked out at {updated_attendance.check_out}")
            
            return Response({
                'success': True,
                'message': 'Check-out successful',
                'attendance': AttendanceSerializer(updated_attendance).data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Check-out error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Check-out failed. Please try again.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_attendance(request):
    """Get current user's attendance history"""
    try:
        employee = request.user.employee
        
        # Get query parameters
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        queryset = Attendance.objects.filter(employee=employee)
        
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        queryset = queryset.order_by('-date')
        
        serializer = AttendanceListSerializer(queryset, many=True)
        
        return Response({
            'success': True,
            'attendances': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"My attendance error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch attendance data'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def attendance_summary(request):
    """Get attendance summary for a period"""
    try:
        employee = request.user.employee
        
        # Get query parameters
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        if not start_date or not end_date:
            return Response({
                'success': False,
                'message': 'Start date and end date are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = Attendance.objects.filter(
            employee=employee,
            date__gte=start_date,
            date__lte=end_date
        )
        
        # Calculate statistics
        total_days = queryset.count()
        present_days = queryset.filter(status='present').count()
        absent_days = queryset.filter(status='absent').count()
        late_days = queryset.filter(status='late').count()
        half_days = queryset.filter(status='half_day').count()
        leave_days = queryset.filter(status='leave').count()
        
        # Calculate hours
        total_hours = queryset.aggregate(
            total=Sum('total_hours')
        )['total'] or 0
        
        average_hours = total_hours / total_days if total_days > 0 else 0
        attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
        
        data = {
            'total_days': total_days,
            'present_days': present_days,
            'absent_days': absent_days,
            'late_days': late_days,
            'half_days': half_days,
            'leave_days': leave_days,
            'total_hours': total_hours,
            'average_hours': average_hours,
            'attendance_rate': attendance_rate
        }
        
        serializer = AttendanceSummarySerializer(data)
        
        return Response({
            'success': True,
            'summary': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Attendance summary error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to generate attendance summary'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def today_attendance(request):
    """Get today's attendance status"""
    try:
        employee = request.user.employee
        today = timezone.now().date()
        
        attendance = Attendance.objects.filter(
            employee=employee,
            date=today
        ).first()
        
        if attendance:
            serializer = AttendanceSerializer(attendance)
            return Response({
                'success': True,
                'attendance': serializer.data,
                'status': 'already_checked_in'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': True,
                'message': 'Not checked in today',
                'status': 'not_checked_in'
            }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Today's attendance error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch today\'s attendance'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def department_attendance(request):
    """Get department attendance summary (Admin only)"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        date = request.GET.get('date')
        if not date:
            date = timezone.now().date()
        
        # Get attendance summary by department
        attendance_data = Attendance.objects.filter(date=date).values(
            'employee__department'
        ).annotate(
            total_employees=Count('id'),
            present_employees=Count('id', filter=Q(status='present')),
            absent_employees=Count('id', filter=Q(status='absent')),
            late_employees=Count('id', filter=Q(status='late'))
        ).order_by('employee__department')
        
        return Response({
            'success': True,
            'date': date,
            'department_stats': list(attendance_data)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Department attendance error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch department attendance'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
