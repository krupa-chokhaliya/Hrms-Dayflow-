from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Employee

User = get_user_model()

class EmployeeSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    user_details = serializers.SerializerMethodField()
    full_name = serializers.ReadOnlyField()
    years_of_service = serializers.ReadOnlyField()
    employment_type_display = serializers.CharField(source='get_employment_type_display', read_only=True)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'user', 'user_details', 'employee_id', 'full_name',
            'department', 'position', 'employment_type', 'employment_type_display',
            'date_of_birth', 'gender', 'marital_status', 'phone', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'hire_date', 'salary', 'work_location', 'manager',
            'is_active', 'years_of_service', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'years_of_service']
    
    def get_user_details(self, obj):
        return {
            'id': obj.user.id,
            'username': obj.user.username,
            'email': obj.user.email,
            'first_name': obj.user.first_name,
            'last_name': obj.user.last_name,
            'role': obj.user.role
        }
    
    def validate_employee_id(self, value):
        """Validate employee ID format and uniqueness"""
        if Employee.objects.filter(employee_id=value).exists():
            if self.instance and self.instance.employee_id == value:
                return value
            raise serializers.ValidationError("Employee ID already exists.")
        return value
    
    def validate_salary(self, value):
        """Validate salary range"""
        if value < 0:
            raise serializers.ValidationError("Salary cannot be negative.")
        if value > 1000000:
            raise serializers.ValidationError("Salary seems unusually high. Please verify.")
        return value
    
    def validate_hire_date(self, value):
        """Validate hire date"""
        from datetime import date
        if value > date.today():
            raise serializers.ValidationError("Hire date cannot be in the future.")
        # Check if hire date is too far in past
        min_date = date.today().replace(year=date.today().year - 50)
        if value < min_date:
            raise serializers.ValidationError("Hire date is too far in the past.")
        return value
    
    def validate_phone(self, value):
        """Validate phone number format"""
        if value and not re.match(r'^\+?1?\d{9,15}$', value):
            raise serializers.ValidationError("Enter a valid phone number.")
        return value
    
    def validate(self, data):
        """Cross-field validation"""
        # Validate manager relationship
        if 'manager' in data and data['manager']:
            if self.instance and self.instance.id == data['manager'].id:
                raise serializers.ValidationError("An employee cannot be their own manager.")
        
        # Validate emergency contact phone if emergency contact name is provided
        if 'emergency_contact_name' in data and data['emergency_contact_name']:
            if not data.get('emergency_contact_phone'):
                raise serializers.ValidationError(
                    "Emergency contact phone is required when emergency contact name is provided."
                )
        
        return data

class EmployeeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new employees with user account"""
    username = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True)
    user_role = serializers.ChoiceField(
        choices=User.ROLE_CHOICES,
        default='employee',
        write_only=True
    )
    
    class Meta:
        model = Employee
        fields = [
            'username', 'email', 'password', 'first_name', 'last_name', 'user_role',
            'employee_id', 'department', 'position', 'employment_type',
            'date_of_birth', 'gender', 'marital_status', 'phone', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'hire_date', 'salary', 'work_location', 'manager', 'is_active'
        ]
    
    def create(self, validated_data):
        # Extract user data
        user_data = {
            'username': validated_data.pop('username'),
            'email': validated_data.pop('email'),
            'password': validated_data.pop('password'),
            'first_name': validated_data.pop('first_name'),
            'last_name': validated_data.pop('last_name'),
            'role': validated_data.pop('user_role')
        }
        
        # Create user account
        user = User.objects.create_user(**user_data)
        
        # Create employee record
        employee = Employee.objects.create(user=user, **validated_data)
        
        return employee

class EmployeeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for employee lists"""
    full_name = serializers.ReadOnlyField()
    department = serializers.CharField()
    position = serializers.CharField()
    employment_type_display = serializers.CharField(source='get_employment_type_display', read_only=True)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'employee_id', 'full_name', 'department', 
            'position', 'employment_type_display', 'is_active'
        ]

class EmployeeUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating employee information"""
    class Meta:
        model = Employee
        fields = [
            'department', 'position', 'employment_type',
            'date_of_birth', 'gender', 'marital_status', 'phone', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'salary', 'work_location', 'manager', 'is_active'
        ]
