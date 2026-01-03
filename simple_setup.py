#!/usr/bin/env python
"""
Dayflow HRMS - Simple Setup Script
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

def main():
    print("🚀 Starting Dayflow HRMS Setup...")
    
    # Change to project directory
    os.chdir('c:/Users/Lenovo/Desktop/DayFlow')
    
    # Set Django settings module
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dayflow.settings')
    
    print("📋 Applying migrations...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    print("👤 Creating test data...")
    execute_from_command_line(['manage.py', 'shell', '-c', '''
from apps.authentication.models import User
from apps.employees.models import Employee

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

print("✅ Test users created!")
print("📊 Test Credentials:")
print("   Admin: admin / admin123")
print("   Employee: employee / employee123")
'''])

if __name__ == '__main__':
    main()
