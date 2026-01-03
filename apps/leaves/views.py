from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
import logging

from .models import Leave, LeaveType, LeaveBalance, LeaveSettings
from .serializers import (
    LeaveSerializer,
    LeaveRequestSerializer,
    LeaveApprovalSerializer,
    LeaveTypeSerializer,
    LeaveBalanceSerializer,
    LeaveSettingsSerializer,
    LeaveSummarySerializer
)

logger = logging.getLogger('dayflow')

class LeaveListCreateView(generics.ListCreateAPIView):
    queryset = Leave.objects.select_related('employee', 'leave_type', 'approved_by').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'leave_type', 'status', 'start_date', 'end_date']
    search_fields = [
        'employee__user__first_name', 'employee__user__last_name',
        'employee__employee_id', 'reason', 'leave_type__name'
    ]
    ordering_fields = ['created_at', 'start_date', 'end_date']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return LeaveRequestSerializer
        return LeaveSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Employees can only see their own leaves
        if user.role == 'employee':
            queryset = queryset.filter(employee=user.employee)
        # Admins can see all leaves
        elif user.role == 'admin':
            employee_id = self.request.query_params.get('employee_id')
            if employee_id:
                queryset = queryset.filter(employee_id=employee_id)
        
        return queryset

class LeaveDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Leave.objects.select_related('employee', 'leave_type', 'approved_by').all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = LeaveSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Employees can only see their own leaves
        if user.role == 'employee':
            queryset = queryset.filter(employee=user.employee)
        
        return queryset

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_leaves(request):
    """Get current user's leave requests"""
    try:
        employee = request.user.employee
        
        # Get query parameters
        status_filter = request.GET.get('status')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        queryset = Leave.objects.filter(employee=employee)
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if start_date:
            queryset = queryset.filter(start_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(end_date__lte=end_date)
        
        queryset = queryset.order_by('-created_at')
        
        serializer = LeaveSerializer(queryset, many=True)
        
        return Response({
            'success': True,
            'leaves': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"My leaves error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch leave data'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def leave_balance(request):
    """Get employee's leave balance"""
    try:
        employee = request.user.employee
        current_year = timezone.now().date().year
        
        # Get all leave balances for current year
        balances = LeaveBalance.objects.filter(
            employee=employee,
            year=current_year
        ).select_related('leave_type')
        
        # Initialize leave types if not exists
        leave_types = LeaveType.objects.all()
        for leave_type in leave_types:
            LeaveBalance.objects.get_or_create(
                employee=employee,
                leave_type=leave_type,
                year=current_year,
                defaults={
                    'total_days': leave_type.max_days_per_year
                }
            )
        
        # Refresh balances
        balances = LeaveBalance.objects.filter(
            employee=employee,
            year=current_year
        ).select_related('leave_type')
        
        serializer = LeaveBalanceSerializer(balances, many=True)
        
        return Response({
            'success': True,
            'year': current_year,
            'balances': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Leave balance error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch leave balance'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def request_leave(request):
    """Submit leave request"""
    try:
        serializer = LeaveRequestSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            leave = serializer.save()
            logger.info(f"Leave request submitted: {leave.id} by {leave.employee.employee_id}")
            
            return Response({
                'success': True,
                'message': 'Leave request submitted successfully',
                'leave': LeaveSerializer(leave).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Leave request error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to submit leave request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def approve_reject_leave(request, leave_id):
    """Approve or reject leave request (Admin only)"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        leave = Leave.objects.get(id=leave_id)
        
        if leave.status != 'pending':
            return Response({
                'success': False,
                'message': 'This leave request has already been processed'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = LeaveApprovalSerializer(
            leave,
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            updated_leave = serializer.save()
            action = 'approved' if updated_leave.status == 'approved' else 'rejected'
            logger.info(f"Leave {leave.id} {action} by {request.user.username}")
            
            return Response({
                'success': True,
                'message': f'Leave request {action} successfully',
                'leave': LeaveSerializer(updated_leave).data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Leave.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Leave request not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Leave approval error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to process leave request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def pending_leaves(request):
    """Get pending leave requests (Admin only)"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        leaves = Leave.objects.filter(
            status='pending'
        ).select_related('employee', 'leave_type').order_by('-created_at')
        
        serializer = LeaveSerializer(leaves, many=True)
        
        return Response({
            'success': True,
            'leaves': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Pending leaves error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch pending leaves'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def leave_summary(request):
    """Get leave summary statistics"""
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
        
        queryset = Leave.objects.filter(
            employee=employee,
            start_date__gte=start_date,
            end_date__lte=end_date
        )
        
        # Calculate statistics
        total_requests = queryset.count()
        pending_requests = queryset.filter(status='pending').count()
        approved_requests = queryset.filter(status='approved').count()
        rejected_requests = queryset.filter(status='rejected').count()
        cancelled_requests = queryset.filter(status='cancelled').count()
        
        # Calculate total leave days
        total_leave_days = queryset.filter(
            status='approved'
        ).aggregate(total=Sum('days_requested'))['total'] or 0
        
        # Get upcoming approved leaves
        upcoming_leaves = queryset.filter(
            status='approved',
            start_date__gt=timezone.now().date()
        ).order_by('start_date')[:5]
        
        upcoming_data = LeaveSerializer(upcoming_leaves, many=True).data
        
        data = {
            'total_requests': total_requests,
            'pending_requests': pending_requests,
            'approved_requests': approved_requests,
            'rejected_requests': rejected_requests,
            'cancelled_requests': cancelled_requests,
            'total_leave_days': total_leave_days,
            'upcoming_leaves': upcoming_data
        }
        
        serializer = LeaveSummarySerializer(data)
        
        return Response({
            'success': True,
            'summary': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Leave summary error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to generate leave summary'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def leave_types(request):
    """Get available leave types"""
    try:
        leave_types = LeaveType.objects.all()
        serializer = LeaveTypeSerializer(leave_types, many=True)
        
        return Response({
            'success': True,
            'leave_types': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Leave types error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch leave types'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def cancel_leave(request, leave_id):
    """Cancel leave request"""
    try:
        leave = Leave.objects.get(id=leave_id, employee=request.user.employee)
        
        if leave.status not in ['pending', 'approved']:
            return Response({
                'success': False,
                'message': 'Cannot cancel leave in current status'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update leave status
        leave.status = 'cancelled'
        leave.save()
        
        # Update leave balance
        try:
            current_year = timezone.now().date().year
            balance = LeaveBalance.objects.get(
                employee=leave.employee,
                leave_type=leave.leave_type,
                year=current_year
            )
            balance.pending_days -= leave.days_requested
            balance.save()
        except Exception as e:
            logger.error(f"Error updating leave balance on cancel: {e}")
        
        logger.info(f"Leave {leave.id} cancelled by {leave.employee.employee_id}")
        
        return Response({
            'success': True,
            'message': 'Leave request cancelled successfully'
        }, status=status.HTTP_200_OK)
        
    except Leave.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Leave request not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Leave cancel error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to cancel leave request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
