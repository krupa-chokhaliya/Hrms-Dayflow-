from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg, Sum, Min, Max
from django.utils import timezone
from datetime import datetime, timedelta
import logging

from .models import Payroll, PayrollSettings, SalarySlip, PayrollAudit
from .serializers import (
    PayrollSerializer,
    PayrollCreateSerializer,
    PayrollListSerializer,
    PayrollUpdateSerializer,
    PayrollSettingsSerializer,
    SalarySlipSerializer,
    PayrollAuditSerializer,
    PayrollSummarySerializer,
    PayrollProcessSerializer
)

logger = logging.getLogger('dayflow')

class PayrollListCreateView(generics.ListCreateAPIView):
    queryset = Payroll.objects.select_related('employee').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'month', 'year', 'status']
    search_fields = [
        'employee__user__first_name', 'employee__user__last_name',
        'employee__employee_id', 'transaction_id', 'bank_account'
    ]
    ordering_fields = ['month', 'year', 'net_salary', 'payment_date']
    ordering = ['-year', '-month']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PayrollCreateSerializer
        return PayrollListSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Employees can only see their own payroll
        if user.role == 'employee':
            queryset = queryset.filter(employee=user.employee)
        # Admins can see all payroll
        elif user.role == 'admin':
            employee_id = self.request.query_params.get('employee_id')
            if employee_id:
                queryset = queryset.filter(employee_id=employee_id)
        
        return queryset

class PayrollDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Payroll.objects.select_related('employee').all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PayrollSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Employees can only see their own payroll
        if user.role == 'employee':
            queryset = queryset.filter(employee=user.employee)
        
        return queryset

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_payroll(request):
    """Get current user's payroll records"""
    try:
        employee = request.user.employee
        
        # Get query parameters
        month = request.GET.get('month')
        year = request.GET.get('year')
        
        queryset = Payroll.objects.filter(employee=employee)
        
        if month:
            queryset = queryset.filter(month=month)
        if year:
            queryset = queryset.filter(year=year)
        
        queryset = queryset.order_by('-year', '-month')
        
        serializer = PayrollListSerializer(queryset, many=True)
        
        return Response({
            'success': True,
            'payrolls': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"My payroll error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch payroll data'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_month_payroll(request):
    """Get current month payroll"""
    try:
        employee = request.user.employee
        current_date = timezone.now().date()
        
        payroll = Payroll.objects.filter(
            employee=employee,
            month=current_date.month,
            year=current_date.year
        ).first()
        
        if payroll:
            serializer = PayrollSerializer(payroll)
            return Response({
                'success': True,
                'payroll': serializer.data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': True,
                'message': 'Payroll not yet generated for current month',
                'payroll': None
            }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Current month payroll error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch current month payroll'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def generate_payroll(request):
    """Generate payroll for employees (Admin only)"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = PayrollProcessSerializer(data=request.data)
        
        if serializer.is_valid():
            month = serializer.validated_data['month']
            year = serializer.validated_data['year']
            employee_ids = serializer.validated_data['employees']
            
            # Get payroll settings
            settings = PayrollSettings.objects.first()
            if not settings:
                return Response({
                    'success': False,
                    'message': 'Payroll settings not configured'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            generated_payrolls = []
            errors = []
            
            for employee_id in employee_ids:
                try:
                    # Get employee details
                    from apps.employees.models import Employee
                    employee = Employee.objects.get(id=employee_id)
                    
                    # Check if payroll already exists
                    existing_payroll = Payroll.objects.filter(
                        employee=employee,
                        month=month,
                        year=year
                    ).first()
                    
                    if existing_payroll:
                        errors.append(f"Payroll already exists for {employee.employee_id}")
                        continue
                    
                    # Create payroll record
                    payroll_data = {
                        'employee': employee,
                        'month': month,
                        'year': year,
                        'basic_salary': employee.salary,
                        'hra': employee.salary * 0.4,  # 40% of basic
                        'da': employee.salary * 0.1,    # 10% of basic
                        'pf_deduction': employee.salary * (settings.pf_percentage / 100),
                        'professional_tax': settings.professional_tax,
                        'working_days': 30,  # Standard working days
                        'present_days': 30,  # Will be updated from attendance
                        'leave_days': 0,
                        'absent_days': 0
                    }
                    
                    payroll = Payroll.objects.create(**payroll_data)
                    generated_payrolls.append(payroll.id)
                    
                    # Create audit log
                    PayrollAudit.objects.create(
                        payroll=payroll,
                        action='created',
                        new_values=payroll_data,
                        performed_by=request.user
                    )
                    
                except Exception as e:
                    errors.append(f"Error generating payroll for employee {employee_id}: {str(e)}")
            
            logger.info(f"Payroll generated for {len(generated_payrolls)} employees by {request.user.username}")
            
            return Response({
                'success': True,
                'message': f'Payroll generated for {len(generated_payrolls)} employees',
                'generated_count': len(generated_payrolls),
                'payroll_ids': generated_payrolls,
                'errors': errors
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Generate payroll error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to generate payroll'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def payroll_summary(request):
    """Get payroll summary statistics"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get query parameters
        month = request.GET.get('month')
        year = request.GET.get('year')
        
        if not month or not year:
            return Response({
                'success': False,
                'message': 'Month and year are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = Payroll.objects.filter(month=month, year=year)
        
        # Calculate statistics
        total_employees = queryset.count()
        total_payroll = queryset.aggregate(
            total=Sum('net_salary')
        )['total'] or 0
        
        processed_payroll = queryset.filter(
            status__in=['processed', 'paid']
        ).aggregate(
            total=Sum('net_salary')
        )['total'] or 0
        
        pending_payroll = queryset.filter(status='pending').aggregate(
            total=Sum('net_salary')
        )['total'] or 0
        
        average_salary = queryset.aggregate(
            avg=Avg('net_salary')
        )['avg'] or 0
        
        highest_salary = queryset.aggregate(
            max=Max('net_salary')
        )['max'] or 0
        
        lowest_salary = queryset.aggregate(
            min=Min('net_salary')
        )['min'] or 0
        
        data = {
            'total_payroll': total_payroll,
            'total_employees': total_employees,
            'processed_payroll': processed_payroll,
            'pending_payroll': pending_payroll,
            'average_salary': average_salary,
            'highest_salary': highest_salary,
            'lowest_salary': lowest_salary
        }
        
        serializer = PayrollSummarySerializer(data)
        
        return Response({
            'success': True,
            'month': month,
            'year': year,
            'summary': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Payroll summary error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to generate payroll summary'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def salary_slips(request):
    """Get salary slips"""
    try:
        employee = request.user.employee
        
        # Get query parameters
        month = request.GET.get('month')
        year = request.GET.get('year')
        
        queryset = SalarySlip.objects.filter(
            payroll__employee=employee
        ).select_related('payroll', 'payroll__employee')
        
        if month:
            queryset = queryset.filter(payroll__month=month)
        if year:
            queryset = queryset.filter(payroll__year=year)
        
        queryset = queryset.order_by('-generated_date')
        
        serializer = SalarySlipSerializer(queryset, many=True)
        
        return Response({
            'success': True,
            'salary_slips': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Salary slips error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch salary slips'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_payslip(request, payroll_id):
    """Download payslip (placeholder)"""
    try:
        employee = request.user.employee
        
        # Get payroll record
        payroll = Payroll.objects.get(
            id=payroll_id,
            employee=employee
        )
        
        # Get salary slip
        salary_slip = SalarySlip.objects.get(payroll=payroll)
        
        # In a real implementation, this would generate and return a PDF file
        # For now, return the payslip details
        serializer = SalarySlipSerializer(salary_slip)
        
        return Response({
            'success': True,
            'message': 'Payslip download functionality would be implemented here',
            'payslip': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Payroll.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Payslip not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Download payslip error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to download payslip'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_payroll_status(request, payroll_id):
    """Update payroll status (Admin only)"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        payroll = Payroll.objects.get(id=payroll_id)
        old_status = payroll.status
        new_status = request.data.get('status')
        
        if new_status not in ['pending', 'processed', 'paid', 'failed']:
            return Response({
                'success': False,
                'message': 'Invalid status'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update payroll status
        payroll.status = new_status
        
        if new_status == 'paid':
            payroll.payment_date = timezone.now().date()
            payroll.transaction_id = request.data.get('transaction_id')
        
        payroll.save()
        
        # Create audit log
        PayrollAudit.objects.create(
            payroll=payroll,
            action='updated',
            old_values={'status': old_status},
            new_values={'status': new_status},
            performed_by=request.user
        )
        
        logger.info(f"Payroll {payroll_id} status updated to {new_status} by {request.user.username}")
        
        return Response({
            'success': True,
            'message': f'Payroll status updated to {new_status}',
            'payroll': PayrollSerializer(payroll).data
        }, status=status.HTTP_200_OK)
        
    except Payroll.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Payroll record not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Update payroll status error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to update payroll status'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def payroll_audit(request):
    """Get payroll audit logs (Admin only)"""
    try:
        if request.user.role != 'admin':
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get query parameters
        payroll_id = request.GET.get('payroll_id')
        action = request.GET.get('action')
        
        queryset = PayrollAudit.objects.select_related('payroll', 'performed_by')
        
        if payroll_id:
            queryset = queryset.filter(payroll_id=payroll_id)
        if action:
            queryset = queryset.filter(action=action)
        
        queryset = queryset.order_by('-created_at')
        
        serializer = PayrollAuditSerializer(queryset, many=True)
        
        return Response({
            'success': True,
            'audit_logs': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Payroll audit error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch audit logs'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
