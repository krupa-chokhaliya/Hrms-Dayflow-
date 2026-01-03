# Dayflow HRMS - Validation, Security & Performance

## 🔒 Security Strategy Overview

### **Security Principles**
- **Defense in Depth**: Multiple layers of security controls
- **Least Privilege**: Users only access what they need
- **Secure by Default**: Secure configurations out of the box
- **Zero Trust**: Verify everything, trust nothing
- **Data Protection**: Encrypt sensitive data at rest and in transit

---

## 🛡️ Authentication & Authorization

### **JWT Authentication Flow**

#### **Token Generation**
```python
# apps/authentication/views.py

from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        # Rate limiting check
        if self.is_rate_limited(request):
            return Response({
                'error': 'Too many login attempts. Please try again later.'
            }, status=429)
        
        # Authenticate user
        user = authenticate(username=username, password=password)
        if not user:
            self.log_failed_attempt(request)
            return Response({
                'error': 'Invalid credentials'
            }, status=401)
        
        if not user.is_active:
            return Response({
                'error': 'Account is deactivated'
            }, status=401)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        # Log successful login
        self.log_successful_login(user, request)
        
        return Response({
            'success': True,
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        })
    
    def is_rate_limited(self, request):
        """Check if IP is rate limited"""
        from django.core.cache import cache
        ip_address = self.get_client_ip(request)
        attempts = cache.get(f'login_attempts_{ip_address}', 0)
        return attempts >= 5
    
    def log_failed_attempt(self, request):
        """Log failed login attempt"""
        from django.core.cache import cache
        ip_address = self.get_client_ip(request)
        cache.set(f'login_attempts_{ip_address}', 
                 cache.get(f'login_attempts_{ip_address}', 0) + 1, 300)  # 5 minutes
    
    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
```

#### **Custom JWT Payload**
```python
# apps/authentication/utils.py

from rest_framework_simplejwt.tokens import RefreshToken
from datetime import datetime, timedelta

class CustomRefreshToken(RefreshToken):
    @classmethod
    def for_user(cls, user):
        token = super().for_user(user)
        
        # Add custom claims
        token['role'] = user.role
        token['employee_id'] = user.employee.id if hasattr(user, 'employee') else None
        token['permissions'] = get_user_permissions(user)
        token['session_id'] = generate_session_id()
        
        return token

def get_user_permissions(user):
    """Get user permissions based on role"""
    if user.role == 'admin':
        return [
            'view_all_employees',
            'manage_employees',
            'approve_leaves',
            'manage_payroll',
            'view_reports'
        ]
    elif user.role == 'employee':
        return [
            'view_own_profile',
            'manage_own_attendance',
            'request_leaves',
            'view_own_payroll'
        ]
    return []

def generate_session_id():
    """Generate unique session ID"""
    import uuid
    return str(uuid.uuid4())
```

### **Role-Based Access Control**

#### **Custom Permissions**
```python
# apps/authentication/permissions.py

from rest_framework.permissions import BasePermission
from django.contrib.auth.models import AnonymousUser

class IsAdminUser(BasePermission):
    """Allow access only to admin users"""
    def has_permission(self, request, view):
        return (
            request.user and 
            isinstance(request.user, AnonymousUser) == False and
            request.user.role == 'admin'
        )

class IsOwnerOrAdmin(BasePermission):
    """Allow access to resource owner or admin"""
    def has_object_permission(self, request, view, obj):
        return (
            request.user.role == 'admin' or 
            (hasattr(obj, 'user') and obj.user.id == request.user.id) or
            (hasattr(obj, 'employee') and obj.employee.user.id == request.user.id)
        )

class HasSpecificPermission(BasePermission):
    """Check if user has specific permission"""
    def __init__(self, permission):
        self.permission = permission
    
    def has_permission(self, request, view):
        user_permissions = request.auth.payload.get('permissions', [])
        return self.permission in user_permissions
```

#### **Permission Decorators**
```python
# utils/decorators.py

from functools import wraps
from django.http import JsonResponse
from rest_framework_simplejwt.exceptions import InvalidToken

def require_permission(permission):
    """Decorator to require specific permission"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            try:
                user_permissions = request.auth.payload.get('permissions', [])
                if permission not in user_permissions:
                    return JsonResponse({
                        'error': 'Insufficient permissions'
                    }, status=403)
                return view_func(request, *args, **kwargs)
            except (AttributeError, InvalidToken):
                return JsonResponse({
                    'error': 'Invalid authentication token'
                }, status=401)
        return wrapper
    return decorator

def validate_employee_access(view_func):
    """Validate employee access to their own data"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        employee_id = kwargs.get('employee_id')
        if employee_id:
            # Admin can access any employee
            if request.user.role == 'admin':
                return view_func(request, *args, **kwargs)
            
            # Employee can only access their own data
            try:
                employee = request.user.employee
                if str(employee.id) != str(employee_id):
                    return JsonResponse({
                        'error': 'Access denied'
                    }, status=403)
            except AttributeError:
                return JsonResponse({
                    'error': 'Employee profile not found'
                }, status=404)
        
        return view_func(request, *args, **kwargs)
    return wrapper
```

---

## ✅ Input Validation

### **Backend Validation**

#### **Custom Validators**
```python
# utils/validators.py

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import re
from datetime import datetime, date

class PhoneNumberValidator(RegexValidator):
    """Validate phone number format"""
    regex = r'^\+?1?\d{9,15}$'
    message = 'Enter a valid phone number.'

class EmployeeIDValidator(RegexValidator):
    """Validate employee ID format"""
    regex = r'^EMP\d{4,6}$'
    message = 'Employee ID must be in format EMP followed by 4-6 digits.'

class SalaryValidator:
    """Validate salary range"""
    def __init__(self, min_salary=0, max_salary=1000000):
        self.min_salary = min_salary
        self.max_salary = max_salary
    
    def __call__(self, value):
        if value < self.min_salary or value > self.max_salary:
            raise ValidationError(
                f'Salary must be between ${self.min_salary} and ${self.max_salary}'
            )

class DateRangeValidator:
    """Validate date range"""
    def __init__(self, max_days=365):
        self.max_days = max_days
    
    def __call__(self, start_date, end_date):
        if start_date > end_date:
            raise ValidationError('Start date must be before end date')
        
        days_diff = (end_date - start_date).days
        if days_diff > self.max_days:
            raise ValidationError(
                f'Date range cannot exceed {self.max_days} days'
            )

class PasswordComplexityValidator:
    """Validate password complexity"""
    def validate(self, password, user=None):
        if len(password) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        
        if not re.search(r'[A-Z]', password):
            raise ValidationError('Password must contain at least one uppercase letter.')
        
        if not re.search(r'[a-z]', password):
            raise ValidationError('Password must contain at least one lowercase letter.')
        
        if not re.search(r'\d', password):
            raise ValidationError('Password must contain at least one digit.')
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError('Password must contain at least one special character.')
    
    def get_help_text(self):
        return (
            'Password must be at least 8 characters long and contain '
            'uppercase, lowercase, digit, and special character.'
        )
```

#### **Serializer Validation**
```python
# apps/employees/serializers.py

from rest_framework import serializers
from django.core.validators import validate_email
from utils.validators import PhoneNumberValidator, EmployeeIDValidator, SalaryValidator

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'
    
    def validate_employee_id(self, value):
        """Validate employee ID uniqueness and format"""
        validator = EmployeeIDValidator()
        validator(value)
        
        # Check uniqueness
        if Employee.objects.filter(employee_id=value).exists():
            raise serializers.ValidationError('Employee ID already exists.')
        
        return value
    
    def validate_email(self, value):
        """Validate email format and uniqueness"""
        validate_email(value)
        
        # Check uniqueness
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Email already exists.')
        
        return value
    
    def validate_salary(self, value):
        """Validate salary range"""
        validator = SalaryValidator(min_salary=15000, max_salary=500000)
        validator(value)
        return value
    
    def validate_hire_date(self, value):
        """Validate hire date is not in future"""
        if value > date.today():
            raise serializers.ValidationError('Hire date cannot be in the future.')
        
        # Check if hire date is too far in past
        min_date = date.today().replace(year=date.today().year - 50)
        if value < min_date:
            raise serializers.ValidationError('Hire date is too far in the past.')
        
        return value
    
    def validate(self, data):
        """Cross-field validation"""
        # Validate phone number if provided
        if 'phone' in data and data['phone']:
            validator = PhoneNumberValidator()
            validator(data['phone'])
        
        return data
```

#### **Leave Request Validation**
```python
# apps/leaves/serializers.py

from rest_framework import serializers
from datetime import datetime, timedelta
from django.utils import timezone

class LeaveRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leave
        fields = ['leave_type', 'start_date', 'end_date', 'reason', 'attachment']
    
    def validate(self, data):
        """Comprehensive leave request validation"""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        leave_type = data.get('leave_type')
        
        # Validate date range
        if start_date and end_date:
            if start_date > end_date:
                raise serializers.ValidationError('Start date must be before end date.')
            
            # Calculate days
            days_requested = (end_date - start_date).days + 1
            
            # Validate maximum days per request
            max_days = self.get_max_days_for_type(leave_type)
            if days_requested > max_days:
                raise serializers.ValidationError(
                    f'Maximum {max_days} days allowed for {leave_type} leave.'
                )
            
            # Check for overlapping leaves
            if self.has_overlapping_leaves(start_date, end_date):
                raise serializers.ValidationError(
                    'You already have leave approved for this period.'
                )
            
            # Check minimum notice period
            if not self.has_sufficient_notice(start_date, leave_type):
                raise serializers.ValidationError(
                    'Insufficient notice period for this leave type.'
                )
        
        return data
    
    def get_max_days_for_type(self, leave_type):
        """Get maximum allowed days for leave type"""
        limits = {
            'sick': 7,
            'casual': 3,
            'annual': 20,
            'maternity': 180,
            'paternity': 15
        }
        return limits.get(leave_type, 5)
    
    def has_overlapping_leaves(self, start_date, end_date):
        """Check for overlapping approved leaves"""
        employee = self.context['request'].user.employee
        overlapping_leaves = Leave.objects.filter(
            employee=employee,
            start_date__lte=end_date,
            end_date__gte=start_date,
            status='approved'
        ).exists()
        return overlapping_leaves
    
    def has_sufficient_notice(self, start_date, leave_type):
        """Check if sufficient notice period is given"""
        notice_periods = {
            'sick': 0,  # No notice required for sick leave
            'casual': 2,  # 2 days notice
            'annual': 14,  # 2 weeks notice
        }
        
        required_days = notice_periods.get(leave_type, 1)
        min_date = timezone.now().date() + timedelta(days=required_days)
        
        return start_date >= min_date
```

### **Frontend Validation**

#### **JavaScript Validation**
```javascript
// frontend/static/js/validation.js

class FormValidator {
    constructor() {
        this.rules = {
            required: (value) => value && value.trim() !== '',
            email: (value) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value),
            phone: (value) => /^\+?1?\d{9,15}$/.test(value),
            password: (value) => {
                return value.length >= 8 &&
                       /[A-Z]/.test(value) &&
                       /[a-z]/.test(value) &&
                       /\d/.test(value) &&
                       /[!@#$%^&*(),.?":{}|<>]/.test(value);
            },
            salary: (value) => {
                const num = parseFloat(value);
                return !isNaN(num) && num >= 15000 && num <= 500000;
            },
            date: (value) => !isNaN(Date.parse(value)),
            futureDate: (value) => new Date(value) > new Date(),
            pastDate: (value) => new Date(value) < new Date()
        };
        
        this.messages = {
            required: 'This field is required',
            email: 'Please enter a valid email address',
            phone: 'Please enter a valid phone number',
            password: 'Password must be at least 8 characters with uppercase, lowercase, digit, and special character',
            salary: 'Salary must be between $15,000 and $500,000',
            date: 'Please enter a valid date',
            futureDate: 'Date cannot be in the past',
            pastDate: 'Date cannot be in the future'
        };
    }
    
    validateField(field, rules = []) {
        const value = field.value;
        const errors = [];
        
        for (const rule of rules) {
            if (typeof rule === 'string') {
                if (!this.rules[rule](value)) {
                    errors.push(this.messages[rule]);
                }
            } else if (typeof rule === 'object') {
                const { type, message } = rule;
                if (!this.rules[type](value)) {
                    errors.push(message || this.messages[type]);
                }
            }
        }
        
        this.showFieldErrors(field, errors);
        return errors.length === 0;
    }
    
    validateForm(form) {
        const fields = form.querySelectorAll('[data-validate]');
        let isValid = true;
        
        fields.forEach(field => {
            const rules = field.dataset.validate.split(',');
            const fieldValid = this.validateField(field, rules);
            isValid = isValid && fieldValid;
        });
        
        return isValid;
    }
    
    showFieldErrors(field, errors) {
        // Remove existing errors
        this.removeFieldErrors(field);
        
        if (errors.length > 0) {
            field.classList.add('is-invalid');
            
            const errorDiv = document.createElement('div');
            errorDiv.className = 'invalid-feedback';
            errorDiv.textContent = errors[0];
            
            field.parentNode.appendChild(errorDiv);
        } else {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    }
    
    removeFieldErrors(field) {
        field.classList.remove('is-invalid', 'is-valid');
        const errorDiv = field.parentNode.querySelector('.invalid-feedback');
        if (errorDiv) {
            errorDiv.remove();
        }
    }
    
    // Real-time validation
    enableRealTimeValidation(form) {
        const fields = form.querySelectorAll('[data-validate]');
        
        fields.forEach(field => {
            field.addEventListener('blur', () => {
                const rules = field.dataset.validate.split(',');
                this.validateField(field, rules);
            });
            
            field.addEventListener('input', () => {
                if (field.classList.contains('is-invalid')) {
                    const rules = field.dataset.validate.split(',');
                    this.validateField(field, rules);
                }
            });
        });
    }
}

// Initialize validator
document.addEventListener('DOMContentLoaded', () => {
    window.formValidator = new FormValidator();
    
    // Enable real-time validation for all forms
    document.querySelectorAll('form[data-realtime-validation]').forEach(form => {
        window.formValidator.enableRealTimeValidation(form);
    });
});
```

#### **HTML Validation Attributes**
```html
<!-- Employee Form with Validation -->
<form id="employeeForm" data-realtime-validation>
    <div class="mb-3">
        <label for="firstName" class="form-label">First Name *</label>
        <input type="text" class="form-control" id="firstName" 
               data-validate="required" maxlength="50" required>
    </div>
    
    <div class="mb-3">
        <label for="email" class="form-label">Email *</label>
        <input type="email" class="form-control" id="email" 
               data-validate="required,email" maxlength="100" required>
    </div>
    
    <div class="mb-3">
        <label for="phone" class="form-label">Phone</label>
        <input type="tel" class="form-control" id="phone" 
               data-validate="phone" pattern="^\+?1?\d{9,15}$">
    </div>
    
    <div class="mb-3">
        <label for="salary" class="form-label">Salary *</label>
        <input type="number" class="form-control" id="salary" 
               data-validate="required,salary" min="15000" max="500000" step="100" required>
    </div>
    
    <div class="mb-3">
        <label for="hireDate" class="form-label">Hire Date *</label>
        <input type="date" class="form-control" id="hireDate" 
               data-validate="required,pastDate" required>
    </div>
</form>
```

---

## 🔐 Security Measures

### **SQL Injection Prevention**

#### **Django ORM Protection**
```python
# Safe: Using Django ORM
employees = Employee.objects.filter(
    department=request.GET.get('department'),
    salary__gte=request.GET.get('min_salary')
)

# Unsafe: Raw SQL (avoid this)
# employees = Employee.objects.raw(
#     f"SELECT * FROM employees_employee WHERE department = '{request.GET.get('department')}'"
# )

# Safe: Parameterized raw SQL if needed
from django.db import connection

def get_custom_report(department, min_salary):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM employees_employee WHERE department = %s AND salary >= %s",
            [department, min_salary]
        )
        return cursor.fetchall()
```

#### **Input Sanitization**
```python
# utils/security.py

import bleach
from django.utils.html import escape

def sanitize_input(input_string):
    """Sanitize user input to prevent XSS"""
    if not input_string:
        return ""
    
    # Remove HTML tags and dangerous attributes
    cleaned = bleach.clean(
        input_string,
        tags=[],  # No HTML tags allowed
        attributes={},
        strip=True
    )
    
    return escape(cleaned)

def sanitize_filename(filename):
    """Sanitize filename to prevent directory traversal"""
    import os
    import re
    
    # Remove path separators
    filename = os.path.basename(filename)
    
    # Remove dangerous characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    
    return filename
```

### **XSS Prevention**

#### **Content Security Policy**
```python
# dayflow/settings.py

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True

# Content Security Policy
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'", "https://cdn.jsdelivr.net")
CSP_STYLE_SRC = ("'self'", "https://cdn.jsdelivr.net", "'unsafe-inline'")
CSP_IMG_SRC = ("'self'", "data:", "https:")
CSP_FONT_SRC = ("'self'", "https://cdn.jsdelivr.net")
CSP_CONNECT_SRC = ("'self'",)

# Middleware for CSP headers
class SecurityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Add CSP headers
        csp = (
            f"default-src {' '.join(CSP_DEFAULT_SRC)}; "
            f"script-src {' '.join(CSP_SCRIPT_SRC)}; "
            f"style-src {' '.join(CSP_STYLE_SRC)}; "
            f"img-src {' '.join(CSP_IMG_SRC)}; "
            f"font-src {' '.join(CSP_FONT_SRC)}; "
            f"connect-src {' '.join(CSP_CONNECT_SRC)}; "
            f"frame-ancestors 'none';"
        )
        
        response['Content-Security-Policy'] = csp
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        
        return response
```

### **CSRF Protection**

#### **Django CSRF Configuration**
```python
# dayflow/settings.py

CSRF_COOKIE_SECURE = True  # Only send over HTTPS
CSRF_COOKIE_HTTPONLY = True  # Prevent JavaScript access
CSRF_TRUSTED_ORIGINS = ['https://yourdomain.com']  # Trusted domains
CSRF_COOKIE_SAMESITE = 'Strict'  # SameSite cookie attribute

# Custom CSRF validation for API
class APICSRFMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.path.startswith('/api/'):
            # For API, check CSRF token in headers
            csrf_token = request.META.get('HTTP_X_CSRFTOKEN')
            if csrf_token:
                request.META['CSRF_COOKIE'] = csrf_token
        
        return self.get_response(request)
```

### **File Upload Security**

#### **Secure File Handling**
```python
# utils/file_handler.py

import os
import magic
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile

class SecureFileHandler:
    ALLOWED_MIME_TYPES = {
        'image/jpeg', 'image/png', 'image/gif',
        'application/pdf', 'text/plain',
        'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    
    @classmethod
    def validate_file(cls, uploaded_file: UploadedFile):
        """Validate uploaded file for security"""
        # Check file size
        if uploaded_file.size > cls.MAX_FILE_SIZE:
            raise ValueError('File size exceeds maximum allowed size')
        
        # Check file extension
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.txt', '.doc', '.docx']
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise ValueError('File type not allowed')
        
        # Check MIME type
        file_mime = magic.from_buffer(uploaded_file.read(1024), mime=True)
        uploaded_file.seek(0)  # Reset file pointer
        
        if file_mime not in cls.ALLOWED_MIME_TYPES:
            raise ValueError('File MIME type not allowed')
        
        return True
    
    @classmethod
    def secure_filename(cls, filename):
        """Generate secure filename"""
        from utils.security import sanitize_filename
        import uuid
        
        # Sanitize filename
        safe_name = sanitize_filename(filename)
        
        # Add UUID to prevent collisions
        name, ext = os.path.splitext(safe_name)
        return f"{uuid.uuid4()}_{name}{ext}"
    
    @classmethod
    def save_file(cls, uploaded_file, upload_dir='uploads'):
        """Save file securely"""
        # Validate file
        cls.validate_file(uploaded_file)
        
        # Generate secure filename
        secure_name = cls.secure_filename(uploaded_file.name)
        
        # Create upload directory if it doesn't exist
        upload_path = os.path.join(settings.MEDIA_ROOT, upload_dir)
        os.makedirs(upload_path, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_path, secure_name)
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        return os.path.join(upload_dir, secure_name)
```

---

## ⚡ Performance Optimization

### **Database Performance**

#### **Query Optimization**
```python
# apps/employees/views.py

from django.db.models import Prefetch, Count, Avg, Sum
from django.core.cache import cache

class EmployeeListView(APIView):
    def get(self, request):
        # Use select_related for foreign keys
        employees = Employee.objects.select_related('user', 'manager').all()
        
        # Use prefetch_related for many-to-many relationships
        # employees = Employee.objects.prefetch_related('skills').all()
        
        # Use aggregation for summary data
        department_stats = Employee.objects.values('department').annotate(
            count=Count('id'),
            avg_salary=Avg('salary')
        )
        
        # Cache expensive queries
        cache_key = 'employee_list'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        # Process data
        data = self.serialize_employees(employees)
        
        # Cache for 15 minutes
        cache.set(cache_key, data, 900)
        
        return Response(data)
```

#### **Database Indexing**
```python
# apps/employees/models.py

from django.db import models

class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=20, unique=True, db_index=True)
    department = models.CharField(max_length=50, db_index=True)
    position = models.CharField(max_length=100)
    hire_date = models.DateField(db_index=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, db_index=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['department', 'position']),
            models.Index(fields=['hire_date', 'salary']),
            models.Index(fields=['employee_id', 'department']),
        ]
```

### **Caching Strategy**

#### **Multi-Level Caching**
```python
# utils/cache.py

from django.core.cache import cache
from django.conf import settings
import time

class CacheManager:
    CACHE_TIMEOUTS = {
        'user_profile': 3600,  # 1 hour
        'employee_list': 900,  # 15 minutes
        'attendance_data': 1800,  # 30 minutes
        'leave_balance': 3600,  # 1 hour
        'reference_data': 86400,  # 24 hours
    }
    
    @classmethod
    def get_cached_data(cls, cache_key, timeout_key=None):
        """Get data from cache with fallback timeout"""
        timeout = cls.CACHE_TIMEOUTS.get(timeout_key, 300)
        return cache.get(cache_key)
    
    @classmethod
    def set_cached_data(cls, cache_key, data, timeout_key=None):
        """Set data in cache with appropriate timeout"""
        timeout = cls.CACHE_TIMEOUTS.get(timeout_key, 300)
        cache.set(cache_key, data, timeout)
    
    @classmethod
    def invalidate_cache_pattern(cls, pattern):
        """Invalidate cache keys matching pattern"""
        from django.core.cache.backends.base import BaseCache
        
        # This is a simplified version
        # In production, you might use Redis pattern matching
        keys_to_delete = []
        
        # Get all keys (implementation depends on cache backend)
        if hasattr(cache, 'keys'):
            all_keys = cache.keys(f'*{pattern}*')
            keys_to_delete.extend(all_keys)
        
        for key in keys_to_delete:
            cache.delete(key)
    
    @classmethod
    def cache_user_data(cls, user_id, data):
        """Cache user-specific data"""
        cache_key = f'user_{user_id}_data'
        cls.set_cached_data(cache_key, data, 'user_profile')
    
    @classmethod
    def get_user_data(cls, user_id):
        """Get cached user data"""
        cache_key = f'user_{user_id}_data'
        return cls.get_cached_data(cache_key, 'user_profile')
```

### **Frontend Performance**

#### **Lazy Loading & Pagination**
```javascript
// frontend/static/js/performance.js

class PerformanceOptimizer {
    constructor() {
        this.intersectionObserver = null;
        this.initializeIntersectionObserver();
    }
    
    initializeIntersectionObserver() {
        // Lazy load images and components
        this.intersectionObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.loadContent(entry.target);
                    this.intersectionObserver.unobserve(entry.target);
                }
            });
        }, {
            rootMargin: '50px'
        });
    }
    
    observeElement(element) {
        if (this.intersectionObserver) {
            this.intersectionObserver.observe(element);
        }
    }
    
    loadContent(element) {
        // Load image
        if (element.dataset.src) {
            element.src = element.dataset.src;
            element.classList.remove('lazy');
        }
        
        // Load component data
        if (element.dataset.url) {
            this.loadComponentData(element);
        }
    }
    
    async loadComponentData(element) {
        try {
            const response = await axios.get(element.dataset.url);
            element.innerHTML = response.data;
            element.classList.add('loaded');
        } catch (error) {
            console.error('Error loading component:', error);
        }
    }
    
    // Infinite scroll pagination
    setupInfiniteScroll(container, loadMoreCallback) {
        let isLoading = false;
        
        const observer = new IntersectionObserver(async (entries) => {
            const entry = entries[0];
            if (entry.isIntersecting && !isLoading) {
                isLoading = true;
                await loadMoreCallback();
                isLoading = false;
            }
        });
        
        const sentinel = document.createElement('div');
        sentinel.className = 'scroll-sentinel';
        container.appendChild(sentinel);
        observer.observe(sentinel);
    }
    
    // Debounce function for search
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    // Throttle function for scroll events
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
}

// Initialize performance optimizer
document.addEventListener('DOMContentLoaded', () => {
    window.performanceOptimizer = new PerformanceOptimizer();
    
    // Observe lazy load elements
    document.querySelectorAll('[data-src]').forEach(element => {
        window.performanceOptimizer.observeElement(element);
    });
});
```

---

## 📊 Monitoring & Logging

### **Security Logging**
```python
# utils/logging.py

import logging
from django.conf import settings
from django.utils import timezone

security_logger = logging.getLogger('security')

class SecurityLogger:
    @staticmethod
    def log_login_attempt(username, ip_address, success=False):
        """Log login attempts"""
        security_logger.info(
            f"Login attempt - User: {username}, IP: {ip_address}, Success: {success}, "
            f"Timestamp: {timezone.now()}"
        )
    
    @staticmethod
    def log_permission_denied(user, resource, action):
        """Log permission denied events"""
        security_logger.warning(
            f"Permission denied - User: {user.username}, Resource: {resource}, "
            f"Action: {action}, Timestamp: {timezone.now()}"
        )
    
    @staticmethod
    def log_suspicious_activity(user, activity, details):
        """Log suspicious activities"""
        security_logger.error(
            f"Suspicious activity - User: {user.username}, Activity: {activity}, "
            f"Details: {details}, Timestamp: {timezone.now()}"
        )
    
    @staticmethod
    def log_data_access(user, table, record_id, action):
        """Log data access for audit trail"""
        security_logger.info(
            f"Data access - User: {user.username}, Table: {table}, "
            f"Record: {record_id}, Action: {action}, Timestamp: {timezone.now()}"
        )
```

### **Performance Monitoring**
```python
# utils/monitoring.py

import time
import logging
from functools import wraps

performance_logger = logging.getLogger('performance')

class PerformanceMonitor:
    @staticmethod
    def monitor_execution_time(func):
        """Decorator to monitor function execution time"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            performance_logger.info(
                f"Function {func.__name__} executed in {execution_time:.2f} seconds"
            )
            
            # Log slow queries
            if execution_time > 2.0:  # 2 seconds threshold
                performance_logger.warning(
                    f"Slow function detected: {func.__name__} took {execution_time:.2f} seconds"
                )
            
            return result
        return wrapper
    
    @staticmethod
    def monitor_database_query(func):
        """Decorator to monitor database queries"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            from django.db import connection
            
            initial_queries = len(connection.queries)
            start_time = time.time()
            
            result = func(*args, **kwargs)
            
            execution_time = time.time() - start_time
            query_count = len(connection.queries) - initial_queries
            
            performance_logger.info(
                f"Function {func.__name__} executed {query_count} queries "
                f"in {execution_time:.2f} seconds"
            )
            
            return result
        return wrapper
```

This comprehensive validation, security, and performance strategy ensures the Dayflow HRMS is robust, secure, and performs well under various conditions while maintaining data integrity and user trust.
