import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dayflow.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.employees.models import Employee

User = get_user_model()

def create_admin_user():
    """Create admin user for testing"""
    try:
        # Check if admin user already exists
        if User.objects.filter(username='admin').exists():
            print("Admin user already exists!")
            return
        
        # Create admin user
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@dayflow.com',
            password='admin123',
            first_name='Admin',
            last_name='User',
            role='admin'
        )
        
        # Create employee record for admin
        employee = Employee.objects.create(
            user=admin_user,
            employee_id='EMP0001',
            department='Management',
            position='System Administrator',
            hire_date='2024-01-01',
            salary=80000.00,
            phone='+1234567890'
        )
        
        print("✅ Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")
        print("Employee ID: EMP0001")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")

def create_test_employee():
    """Create a test employee"""
    try:
        # Check if test employee already exists
        if User.objects.filter(username='employee').exists():
            print("Test employee already exists!")
            return
        
        # Create test employee user
        emp_user = User.objects.create_user(
            username='employee',
            email='employee@dayflow.com',
            password='employee123',
            first_name='John',
            last_name='Doe',
            role='employee'
        )
        
        # Create employee record
        employee = Employee.objects.create(
            user=emp_user,
            employee_id='EMP0002',
            department='IT',
            position='Software Developer',
            hire_date='2024-02-01',
            salary=60000.00,
            phone='+1234567891'
        )
        
        print("✅ Test employee created successfully!")
        print("Username: employee")
        print("Password: employee123")
        print("Employee ID: EMP0002")
        
    except Exception as e:
        print(f"❌ Error creating test employee: {e}")

if __name__ == '__main__':
    create_admin_user()
    create_test_employee()
