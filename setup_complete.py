#!/usr/bin/env python
"""
Dayflow HRMS - Complete Setup Script
This script will:
1. Create test users (admin and employee)
2. Create sample data
3. Set up the database
4. Start the server
5. Provide test credentials
"""

import os
import sys
import django
from django.core.management import execute_from_command_line
from django.conf import settings

def setup_project():
    """Set up the Dayflow HRMS project"""
    print("🚀 Setting up Dayflow HRMS...")
    
    # Change to project directory
    os.chdir('c:/Users/Lenovo/Desktop/DayFlow')
    
    # Set Django settings module
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dayflow.settings')
    
    # Apply migrations
    print("📋 Applying database migrations...")
    try:
        execute_from_command_line(sys.argv, ['migrate', '--noinput'])
        print("✅ Migrations applied successfully")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False
    
    # Create superuser if not exists
    print("👤 Creating superuser...")
    try:
        execute_from_command_line(sys.argv, ['createsuperuser', '--noinput'])
        print("✅ Superuser created/updated successfully")
    except Exception as e:
        print(f"❌ Superuser creation failed: {e}")
        return False
    
    # Create test users
    print("👥 Creating test users...")
    create_test_users()
    
    # Create sample data
    print("📊 Creating sample data...")
    create_sample_data()
    
    print("✅ Setup completed successfully!")
    return True

def create_test_users():
    """Create admin and employee test users"""
    from apps.authentication.models import User
    from apps.employees.models import Employee
    
    try:
        # Create admin user
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@dayflow.com',
            password='admin123',
            first_name='Admin',
            last_name='User',
            role='admin',
            is_staff=True,
            is_superuser=True
        )
        
        # Create employee user
        employee_user = User.objects.create_user(
            username='employee',
            email='employee@dayflow.com',
            password='employee123',
            first_name='John',
            last_name='Doe',
            role='employee'
        )
        
        # Create employee profiles
        Employee.objects.create(
            user=admin_user,
            employee_id='EMP0001',
            department='Management',
            position='System Administrator',
            hire_date='2024-01-01',
            salary=80000.00,
            phone='+1234567890'
        )
        
        Employee.objects.create(
            user=employee_user,
            employee_id='EMP0002',
            department='IT',
            position='Software Developer',
            hire_date='2024-02-01',
            salary=60000.00,
            phone='+1234567891'
        )
        
        print("✅ Test users created successfully")
        print("📋 Test Credentials:")
        print("   Admin User:")
        print("     Username: admin")
        print("     Password: admin123")
        print("   Employee User:")
        print("     Username: employee")
        print("     Password: employee123")
        
    except Exception as e:
        print(f"❌ Error creating test users: {e}")
        return False

def create_sample_data():
    """Create sample data for testing"""
    from apps.employees.models import Employee
    from apps.attendance.models import Attendance
    from apps.leaves.models import Leave, LeaveType, LeaveBalance
    from apps.payroll.models import Payroll, PayrollSettings
    from django.utils import timezone
    from datetime import datetime, timedelta
    
    try:
        print("📊 Creating sample data...")
        
        # Create leave types
        leave_types = [
            {'name': 'Sick Leave', 'code': 'SL', 'max_days_per_year': 12, 'requires_approval': True, 'requires_documentation': False, 'is_paid': True},
            {'name': 'Casual Leave', 'code': 'CL', 'max_days_per_year': 8, 'requires_approval': True, 'requires_documentation': False, 'is_paid': True},
            {'name': 'Annual Leave', 'code': 'AL', 'max_days_per_year': 20, 'requires_approval': True, 'requires_documentation': False, 'is_paid': True},
        ]
        
        for leave_type_data in leave_types:
            LeaveType.objects.get_or_create(
                name=leave_type['name'],
                code=leave_type['code'],
                description=f"{leave_type['name']} leave type",
                max_days_per_year=leave_type['max_days_per_year'],
                requires_approval=leave_type['requires_approval'],
                requires_documentation=leave_type['requires_documentation'],
                is_paid=leave_type['is_paid']
            )
        
        # Create sample employees
        employees = Employee.objects.all()
        for employee in employees[:5]:  # Limit to first 5 for demo
            # Create sample attendance
            today = timezone.now().date()
            for i in range(5):
                Attendance.objects.create(
                    employee=employee,
                    date=today - timedelta(days=i),
                    check_in=timezone.now().time().replace(hour=9+i),
                    check_out=timezone.now().time().replace(hour=17+i),
                    status='present' if i < 3 else 'late',
                    total_hours=8.0 + (i * 0.5),
                    notes=f"Sample attendance record {i+1}"
                )
            
            # Create sample leaves
            for i in range(3):
                Leave.objects.create(
                    employee=employee,
                    leave_type=LeaveType.objects.get(code='SL'),
                    start_date=today + timedelta(days=i*5),
                    end_date=today + timedelta(days=i*5+2),
                    days_requested=i+1,
                    reason=f"Sample sick leave {i+1}",
                    status='approved'
                )
        
        # Create sample payroll
        current_month = timezone.now().month
        current_year = timezone.now().year
        
        for employee in employees:
            Payroll.objects.create(
                employee=employee,
                month=current_month,
                year=current_year,
                basic_salary=employee.salary,
                hra=employee.salary * 0.4, # 40% HRA
                da=employee.salary * 0.1, # 10% DA
                special_allowance=employee.salary * 0.05, # 5% Special Allowance
                pf_deduction=employee.salary * 0.12, # 12% PF
                tax_deduction=employee.salary * 0.05, # 5% Tax
                net_salary=employee.salary * 0.78, # Net after deductions
                payment_date=today.date(),
                status='paid'
            )
        
        print("✅ Sample data created successfully")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        return False

def start_server():
    """Start the Django development server"""
    print("🚀 Starting Django development server...")
    print("🌐 Server will be available at: http://localhost:8000")
    print("📊 Test Credentials:")
    print("   Admin: admin / admin123")
        print("   Employee: employee / employee123")
        print("📱 Open your browser and navigate to the application!")
    
    try:
        execute_from_command_line(sys.argv, ['runserver'])
        print("✅ Server started successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("🎯 Dayflow HRMS Setup Script")
    print("=" * 60)
    
    success = True
    success &= setup_project()
    success &= create_test_users()
    success &= create_sample_data()
    
    if success:
        start_server()
        print("\n" + "=" * 60)
        print("🎉 SETUP COMPLETE!")
        print("🎯 Dayflow HRMS is ready for testing!")
        print("📱 Access the application at: http://localhost:8000")
        print("📊 Use the test credentials provided above")
    else:
        print("\n" + "=" * 60)
        print("❌ SETUP FAILED!")
        print("❌ Please check the error messages above")
        sys.exit(1)
