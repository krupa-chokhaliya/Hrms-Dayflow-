# Dayflow HRMS - Beginner Implementation Roadmap

## 🚀 Phase 1: Foundation Setup (Week 1-2)

### **Environment Setup**
```bash
# 1. Create project directory
mkdir Dayflow && cd Dayflow

# 2. Set up Python virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install Django and dependencies
pip install django djangorestframework django-cors-headers
pip install pillow python-decouple
pip install djangorestframework-simplejwt

# 4. Create Django project
django-admin startproject dayflow .
```

### **Initial Configuration**
```python
# dayflow/settings.py - Basic setup
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'apps.authentication',
    'apps.employees',
]

# Database setup (SQLite for development)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

---

## 🏗️ Phase 2: Core Authentication (Week 3)

### **Create User Model**
```python
# apps/authentication/models.py
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('employee', 'Employee'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    phone = models.CharField(max_length=20, blank=True)
```

### **Authentication API**
```python
# apps/authentication/views.py
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework_simplejwt.tokens import RefreshToken

@api_view(['POST'])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    user = authenticate(username=username, password=password)
    if user:
        refresh = RefreshToken.for_user(user)
        return Response({
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'user': {
                'id': user.id,
                'username': user.username,
                'role': user.role
            }
        })
    return Response({'error': 'Invalid credentials'}, status=401)
```

---

## 👥 Phase 3: Employee Management (Week 4-5)

### **Employee Model**
```python
# apps/employees/models.py
class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=50)
    position = models.CharField(max_length=100)
    hire_date = models.DateField()
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
```

### **Employee CRUD API**
```python
# apps/employees/views.py
from rest_framework import generics
from .models import Employee
from .serializers import EmployeeSerializer

class EmployeeListCreate(generics.ListCreateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
```

---

## ⏰ Phase 4: Attendance System (Week 6)

### **Attendance Model**
```python
# apps/attendance/models.py
class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default='present')
    
    class Meta:
        unique_together = ['employee', 'date']
```

### **Check-in/Check-out API**
```python
# apps/attendance/views.py
@api_view(['POST'])
def check_in(request):
    employee = request.user.employee
    today = timezone.now().date()
    
    attendance, created = Attendance.objects.get_or_create(
        employee=employee,
        date=today,
        defaults={'check_in': timezone.now().time()}
    )
    
    return Response({'message': 'Checked in successfully'})
```

---

## 🏖️ Phase 5: Leave Management (Week 7-8)

### **Leave Model**
```python
# apps/leaves/models.py
class Leave(models.Model):
    LEAVE_TYPES = [
        ('sick', 'Sick Leave'),
        ('casual', 'Casual Leave'),
        ('annual', 'Annual Leave'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, default='pending')
```

### **Leave Request API**
```python
# apps/leaves/views.py
@api_view(['POST'])
def request_leave(request):
    employee = request.user.employee
    data = request.data
    
    leave = Leave.objects.create(
        employee=employee,
        leave_type=data['leave_type'],
        start_date=data['start_date'],
        end_date=data['end_date'],
        reason=data['reason']
    )
    
    return Response({'message': 'Leave request submitted'})
```

---

## 💰 Phase 6: Payroll System (Week 9)

### **Payroll Model**
```python
# apps/payroll/models.py
class Payroll(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.IntegerField()
    year = models.IntegerField()
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    allowances = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        unique_together = ['employee', 'month', 'year']
```

---

## 🎨 Phase 7: Frontend Development (Week 10-12)

### **Basic HTML Structure**
```html
<!-- templates/base.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Dayflow HRMS</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container-fluid">
            <a class="navbar-brand" href="#">Dayflow</a>
            <div class="navbar-nav ms-auto">
                <span class="navbar-text" id="userName">User</span>
                <button class="btn btn-outline-light" onclick="logout()">Logout</button>
            </div>
        </div>
    </nav>
    
    <div class="container-fluid mt-4">
        <div id="appContent">
            <!-- Dynamic content will be loaded here -->
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/axios/dist/axios.min.js"></script>
    <script src="/static/js/app.js"></script>
</body>
</html>
```

### **JavaScript Application**
```javascript
// static/js/app.js
class DayflowApp {
    constructor() {
        this.token = localStorage.getItem('token');
        this.user = JSON.parse(localStorage.getItem('user') || '{}');
        this.initializeApp();
    }
    
    initializeApp() {
        if (this.token) {
            this.showDashboard();
        } else {
            this.showLogin();
        }
    }
    
    async login(username, password) {
        try {
            const response = await axios.post('/api/auth/login/', {
                username, password
            });
            
            this.token = response.data.access_token;
            this.user = response.data.user;
            
            localStorage.setItem('token', this.token);
            localStorage.setItem('user', JSON.stringify(this.user));
            
            this.showDashboard();
        } catch (error) {
            alert('Login failed: ' + error.response.data.error);
        }
    }
    
    showDashboard() {
        // Load dashboard content based on user role
        if (this.user.role === 'admin') {
            this.loadAdminDashboard();
        } else {
            this.loadEmployeeDashboard();
        }
    }
}

// Initialize app
const app = new DayflowApp();
```

---

## 🤖 Phase 8: AI Features (Week 13)

### **Simple Chatbot**
```python
# apps/ai_features/views.py
@api_view(['POST'])
def chatbot_response(request):
    query = request.data.get('query', '').lower()
    
    # Simple rule-based responses
    if 'leave balance' in query:
        return Response({
            'response': 'Your leave balance is available in the Leave section.'
        })
    elif 'salary' in query:
        return Response({
            'response': 'Please check the Payroll section for salary information.'
        })
    else:
        return Response({
            'response': 'I can help you with leave balance, salary, and attendance queries.'
        })
```

---

## 📱 Phase 9: Offline Support (Week 14)

### **Basic Offline Storage**
```javascript
// static/js/offline.js
class OfflineManager {
    constructor() {
        this.setupServiceWorker();
        this.setupOfflineDetection();
    }
    
    setupOfflineDetection() {
        window.addEventListener('online', () => {
            this.syncOfflineData();
        });
        
        window.addEventListener('offline', () => {
            this.showOfflineMessage();
        });
    }
    
    queueAction(action) {
        const queue = JSON.parse(localStorage.getItem('actionQueue') || '[]');
        queue.push({...action, timestamp: Date.now()});
        localStorage.setItem('actionQueue', JSON.stringify(queue));
    }
    
    async syncOfflineData() {
        const queue = JSON.parse(localStorage.getItem('actionQueue') || '[]');
        
        for (const action of queue) {
            try {
                await axios.post(action.url, action.data);
            } catch (error) {
                console.error('Sync failed:', error);
            }
        }
        
        localStorage.setItem('actionQueue', JSON.stringify([]));
    }
}
```

---

## 🧪 Phase 10: Testing & Deployment (Week 15-16)

### **Basic Tests**
```python
# tests/test_authentication.py
from django.test import TestCase
from django.contrib.auth.models import User

class AuthenticationTest(TestCase):
    def test_login_success(self):
        User.objects.create_user(username='test', password='pass123')
        
        response = self.client.post('/api/auth/login/', {
            'username': 'test',
            'password': 'pass123'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('access_token', response.data)
```

### **Deployment Setup**
```python
# requirements.txt
Django==4.2.0
djangorestframework==3.14.0
djangorestframework-simplejwt==5.2.2
django-cors-headers==4.0.0
Pillow==9.5.0
python-decouple==3.8
```

---

## 🎯 Beginner Tips

### **Development Approach**
1. **Start Simple**: Build basic functionality first
2. **Test Often**: Write tests as you develop
3. **Use Documentation**: Refer to Django/DRF docs
4. **Debug Systematically**: Use print statements and logs
5. **Version Control**: Commit frequently with clear messages

### **Common Pitfalls to Avoid**
- Don't skip database migrations
- Always validate user input
- Don't hardcode sensitive data
- Test with different user roles
- Don't forget error handling

### **Learning Resources**
- Django Documentation: https://docs.djangoproject.com/
- DRF Documentation: https://www.django-rest-framework.org/
- Bootstrap Documentation: https://getbootstrap.com/docs/
- JavaScript MDN: https://developer.mozilla.org/en-US/docs/Web/JavaScript

---

## 📈 Project Timeline

| Week | Focus | Deliverables |
|------|-------|--------------|
| 1-2 | Setup | Django project, basic config |
| 3 | Authentication | Login/logout, user management |
| 4-5 | Employees | CRUD operations, profiles |
| 6 | Attendance | Check-in/out system |
| 7-8 | Leaves | Request/approval workflow |
| 9 | Payroll | Salary management |
| 10-12 | Frontend | Complete UI implementation |
| 13 | AI Features | Chatbot, predictions |
| 14 | Offline | Local storage, sync |
| 15-16 | Testing/Deploy | Tests, deployment setup |

This roadmap provides a structured approach for beginners to build a complete HRMS system while learning modern web development practices.
