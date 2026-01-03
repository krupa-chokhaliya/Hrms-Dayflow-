from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
import logging

from .models import Employee
from .serializers import (
    EmployeeSerializer, 
    EmployeeCreateSerializer,
    EmployeeListSerializer,
    EmployeeUpdateSerializer
)

logger = logging.getLogger('dayflow')

class EmployeeListCreateView(generics.ListCreateAPIView):
    queryset = Employee.objects.select_related('user', 'manager').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['department', 'employment_type', 'is_active']
    search_fields = [
        'user__first_name', 'user__last_name', 'user__email',
        'employee_id', 'department', 'position'
    ]
    ordering_fields = ['hire_date', 'salary', 'employee_id']
    ordering = ['-hire_date']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EmployeeCreateSerializer
        return EmployeeListSerializer
    
    def perform_create(self, serializer):
        # Log employee creation
        employee = serializer.save()
        logger.info(f"Employee created: {employee.employee_id} by {self.request.user.username}")
        return employee

class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.select_related('user', 'manager').all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return EmployeeUpdateSerializer
        return EmployeeSerializer
    
    def perform_update(self, serializer):
        employee = serializer.save()
        logger.info(f"Employee updated: {employee.employee_id} by {self.request.user.username}")
    
    def perform_destroy(self, instance):
        logger.info(f"Employee deleted: {instance.employee_id} by {self.request.user.username}")
        instance.delete()

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_profile(request):
    """Get current user's employee profile"""
    try:
        employee = request.user.employee
        serializer = EmployeeSerializer(employee)
        return Response({
            'success': True,
            'employee': serializer.data
        }, status=status.HTTP_200_OK)
    except Employee.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Employee profile not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Profile fetch error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch profile'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_my_profile(request):
    """Update current user's employee profile"""
    try:
        employee = request.user.employee
        serializer = EmployeeUpdateSerializer(
            employee, 
            data=request.data, 
            partial=request.method == 'PATCH'
        )
        
        if serializer.is_valid():
            serializer.save()
            logger.info(f"Profile updated: {employee.employee_id} by {request.user.username}")
            
            return Response({
                'success': True,
                'message': 'Profile updated successfully',
                'employee': serializer.data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Employee.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Employee profile not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Profile update error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to update profile'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def department_stats(request):
    """Get employee statistics by department"""
    try:
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        stats = Employee.objects.values('department').annotate(
            total_employees=models.Count('id'),
            active_employees=models.Count('id', filter=models.Q(is_active=True)),
            avg_salary=models.Avg('salary')
        ).order_by('department')
        
        return Response({
            'success': True,
            'stats': list(stats)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Department stats error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to fetch department statistics'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_employees(request):
    """Advanced employee search"""
    try:
        query = request.GET.get('q', '').strip()
        department = request.GET.get('department', '')
        is_active = request.GET.get('is_active', '')
        
        employees = Employee.objects.select_related('user', 'manager')
        
        # Apply filters
        if query:
            employees = employees.filter(
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query) |
                Q(user__email__icontains=query) |
                Q(employee_id__icontains=query) |
                Q(position__icontains=query)
            )
        
        if department:
            employees = employees.filter(department__icontains=department)
        
        if is_active:
            employees = employees.filter(is_active=is_active.lower() == 'true')
        
        serializer = EmployeeListSerializer(employees, many=True)
        
        return Response({
            'success': True,
            'count': len(serializer.data),
            'employees': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Employee search error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Search failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
