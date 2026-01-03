# Dayflow HRMS - Git Workflow & Debugging Practices

## 🌿 Git Strategy Overview

### **Branching Strategy**
- **Main Branch**: `main` - Production-ready code
- **Development Branch**: `develop` - Integration branch for features
- **Feature Branches**: `feature/feature-name` - Individual features
- **Bugfix Branches**: `bugfix/bug-description` - Bug fixes
- **Hotfix Branches**: `hotfix/urgent-fix` - Critical production fixes

### **Workflow Philosophy**
- **Feature Isolation**: Each feature in its own branch
- **Continuous Integration**: Regular merges to develop
- **Code Review**: All changes require review
- **Automated Testing**: Tests run on every push
- **Clean History**: Meaningful commit messages

---

## 🌳 Branch Management

### **Branch Structure**
```
main                    # Production code
├── develop            # Development integration
│   ├── feature/auth   # Authentication feature
│   ├── feature/employees # Employee management
│   ├── feature/attendance # Attendance tracking
│   ├── feature/leaves # Leave management
│   ├── feature/payroll # Payroll system
│   ├── feature/ai-chatbot # AI chatbot
│   └── bugfix/login-error # Login bug fix
└── hotfix/security-patch # Urgent security fix
```

### **Branch Creation Commands**

#### **Feature Branch**
```bash
# Create and switch to feature branch
git checkout develop
git pull origin develop
git checkout -b feature/employee-management

# Push to remote
git push -u origin feature/employee-management
```

#### **Bugfix Branch**
```bash
# Create bugfix branch from develop
git checkout develop
git pull origin develop
git checkout -b bugfix/attendance-validation

# Push to remote
git push -u origin bugfix/attendance-validation
```

#### **Hotfix Branch**
```bash
# Create hotfix branch from main
git checkout main
git pull origin main
git checkout -b hotfix/critical-security-fix

# Push to remote
git push -u origin hotfix/critical-security-fix
```

---

## 📝 Commit Standards

### **Commit Message Format**
```
<type>(<scope>): <subject>

<body>

<footer>
```

#### **Commit Types**
- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code formatting (no functional changes)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks
- **perf**: Performance improvements
- **sec**: Security changes

#### **Commit Examples**

**Feature Commit**
```
feat(auth): Add JWT token refresh functionality

- Implement token refresh endpoint
- Add automatic token refresh in frontend
- Update authentication middleware
- Add unit tests for refresh logic

Closes #123
```

**Bugfix Commit**
```
fix(attendance): Fix check-in validation for duplicate entries

- Add unique constraint check for same-day attendance
- Update validation logic to prevent duplicate check-ins
- Add proper error messages for duplicate attempts
- Update frontend to handle validation errors

Fixes #145
```

**Refactor Commit**
```
refactor(employees): Optimize employee list query performance

- Replace N+1 queries with select_related
- Add database indexes for frequently queried fields
- Implement caching for employee data
- Update serializer to use optimized queries

Performance improvement: 50% faster load times
```

### **Commit Guidelines**

#### **Do's**
- ✅ Use present tense ("Add" not "Added")
- ✅ Keep subject line under 50 characters
- ✅ Capitalize subject line
- ✅ Include issue numbers when applicable
- ✅ Explain what and why, not how
- ✅ Keep related changes in one commit

#### **Don'ts**
- ❌ Don't commit broken code
- ❌ Don't mix multiple features in one commit
- ❌ Don't include sensitive data
- ❌ Don't use vague commit messages
- ❌ Don't commit large files without reason

---

## 🔄 Pull Request Process

### **Pull Request Template**
```markdown
## Description
Brief description of changes made in this PR.

## Type of Change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update
- [ ] Refactoring (no functional changes)
- [ ] Performance improvement
- [ ] Security fix

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] Cross-browser testing completed
- [ ] Mobile responsive testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated if needed
- [ ] Database migrations included if applicable
- [ ] Environment variables documented if needed

## Screenshots (if applicable)
Add screenshots to demonstrate changes.

## Related Issues
Closes #issue_number
Fixes #issue_number

## Additional Notes
Any additional information reviewers should know.
```

### **Pull Request Workflow**

#### **1. Create Pull Request**
```bash
# After completing feature development
git add .
git commit -m "feat(feature-name): Complete feature implementation"
git push origin feature/feature-name

# Create PR through GitHub/GitLab interface
# Target: develop branch
```

#### **2. Code Review Process**
```bash
# After PR is created and reviewed
# Address reviewer comments
git add .
git commit -m "fix: Address code review comments"
git push origin feature/feature-name

# Continue until approved
```

#### **3. Merge to Develop**
```bash
# After PR approval
git checkout develop
git pull origin develop
git merge origin/feature/feature-name
git push origin develop

# Delete feature branch
git branch -d feature/feature-name
git push origin --delete feature/feature-name
```

#### **4. Release to Main**
```bash
# When ready for release
git checkout main
git pull origin main
git merge origin/develop
git tag v1.0.0
git push origin main --tags
```

---

## 🐛 Debugging Practices

### **Backend Debugging**

#### **Django Debug Toolbar**
```python
# dayflow/settings.py

if DEBUG:
    INSTALLED_APPS += [
        'debug_toolbar',
    ]
    
    MIDDLEWARE += [
        'debug_toolbar.middleware.DebugToolbarMiddleware',
    ]
    
    INTERNAL_IPS = [
        '127.0.0.1',
    ]
```

#### **Custom Logging Configuration**
```python
# dayflow/settings.py

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'dayflow.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'dayflow': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
            'propagate': True,
        },
        'security': {
            'handlers': ['file'],
            'level': 'WARNING',
            'propagate': True,
        },
    },
}
```

#### **Debug Decorators**
```python
# utils/debug.py

import logging
import time
from functools import wraps

debug_logger = logging.getLogger('debug')

def debug_function(func):
    """Decorator to debug function execution"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        debug_logger.debug(f"Entering {func.__name__} with args: {args}, kwargs: {kwargs}")
        
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            debug_logger.debug(f"Exiting {func.__name__} successfully in {execution_time:.2f}s")
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            debug_logger.error(f"Error in {func.__name__} after {execution_time:.2f}s: {str(e)}")
            raise
    return wrapper

def debug_query(func):
    """Decorator to debug database queries"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        from django.db import connection
        
        initial_queries = len(connection.queries)
        debug_logger.debug(f"Query count before {func.__name__}: {initial_queries}")
        
        result = func(*args, **kwargs)
        
        final_queries = len(connection.queries)
        new_queries = final_queries - initial_queries
        
        debug_logger.debug(f"Query count after {func.__name__}: {final_queries} (+{new_queries})")
        
        # Log slow queries
        for query in connection.queries[initial_queries:]:
            if float(query['time']) > 0.1:  # 100ms threshold
                debug_logger.warning(f"Slow query detected: {query['sql']}")
        
        return result
    return wrapper
```

#### **Error Handling Middleware**
```python
# utils/middleware.py

import logging
import traceback
from django.http import JsonResponse
from django.conf import settings

error_logger = logging.getLogger('error')

class ErrorHandlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        return response
    
    def process_exception(self, request, exception):
        """Handle uncaught exceptions"""
        if settings.DEBUG:
            return None  # Let Django's debug page handle it
        
        # Log the error
        error_logger.error(
            f"Uncaught exception: {str(exception)}\n"
            f"Path: {request.path}\n"
            f"Method: {request.method}\n"
            f"User: {request.user if request.user.is_authenticated else 'Anonymous'}\n"
            f"Traceback: {traceback.format_exc()}"
        )
        
        # Return appropriate error response
        if request.path.startswith('/api/'):
            return JsonResponse({
                'error': 'Internal server error',
                'message': 'Something went wrong. Please try again later.'
            }, status=500)
        
        return None
```

### **Frontend Debugging**

#### **JavaScript Error Handling**
```javascript
// frontend/static/js/debug.js

class DebugManager {
    constructor() {
        this.isDebugMode = process.env.NODE_ENV === 'development';
        this.errorLog = [];
        this.initializeErrorHandling();
    }
    
    initializeErrorHandling() {
        // Global error handler
        window.addEventListener('error', (event) => {
            this.logError('JavaScript Error', {
                message: event.message,
                filename: event.filename,
                lineno: event.lineno,
                colno: event.colno,
                stack: event.error?.stack
            });
        });
        
        // Unhandled promise rejections
        window.addEventListener('unhandledrejection', (event) => {
            this.logError('Unhandled Promise Rejection', {
                reason: event.reason,
                stack: event.reason?.stack
            });
        });
        
        // API request interceptor
        this.setupAxiosInterceptors();
    }
    
    setupAxiosInterceptors() {
        // Request interceptor
        axios.interceptors.request.use(
            (config) => {
                if (this.isDebugMode) {
                    console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.url}`, {
                        data: config.data,
                        params: config.params
                    });
                }
                return config;
            },
            (error) => {
                this.logError('API Request Error', {
                    config: error.config,
                    message: error.message
                });
                return Promise.reject(error);
            }
        );
        
        // Response interceptor
        axios.interceptors.response.use(
            (response) => {
                if (this.isDebugMode) {
                    console.log(`✅ API Response: ${response.config.method?.toUpperCase()} ${response.config.url}`, {
                        status: response.status,
                        data: response.data
                    });
                }
                return response;
            },
            (error) => {
                this.logError('API Response Error', {
                    url: error.config?.url,
                    method: error.config?.method,
                    status: error.response?.status,
                    data: error.response?.data,
                    message: error.message
                });
                return Promise.reject(error);
            }
        );
    }
    
    logError(type, details) {
        const errorEntry = {
            timestamp: new Date().toISOString(),
            type: type,
            details: details,
            userAgent: navigator.userAgent,
            url: window.location.href
        };
        
        this.errorLog.push(errorEntry);
        
        // Log to console in debug mode
        if (this.isDebugMode) {
            console.error(`🔴 ${type}:`, details);
        }
        
        // Send to server in production
        if (!this.isDebugMode) {
            this.sendErrorToServer(errorEntry);
        }
    }
    
    async sendErrorToServer(errorEntry) {
        try {
            await axios.post('/api/debug/log-error/', errorEntry);
        } catch (e) {
            console.error('Failed to send error to server:', e);
        }
    }
    
    // Performance monitoring
    measurePerformance(name, fn) {
        return async (...args) => {
            const startTime = performance.now();
            
            try {
                const result = await fn(...args);
                const endTime = performance.now();
                const duration = endTime - startTime;
                
                if (this.isDebugMode) {
                    console.log(`⏱️ ${name} took ${duration.toFixed(2)}ms`);
                }
                
                return result;
            } catch (error) {
                const endTime = performance.now();
                const duration = endTime - startTime;
                
                this.logError('Performance Error', {
                    functionName: name,
                    duration: duration,
                    error: error.message
                });
                
                throw error;
            }
        };
    }
    
    // Network status monitoring
    monitorNetworkStatus() {
        const updateNetworkStatus = () => {
            const status = navigator.onLine ? 'online' : 'offline';
            console.log(`🌐 Network status: ${status}`);
            
            // Show user notification
            if (!navigator.onLine) {
                this.showNetworkNotification('offline');
            } else {
                this.showNetworkNotification('online');
            }
        };
        
        window.addEventListener('online', updateNetworkStatus);
        window.addEventListener('offline', updateNetworkStatus);
    }
    
    showNetworkNotification(status) {
        const notification = document.createElement('div');
        notification.className = `network-notification ${status}`;
        notification.innerHTML = `
            <div class="alert alert-${status === 'online' ? 'success' : 'warning'}">
                <i class="bi bi-wifi-${status === 'online' ? 'on' : 'off'}"></i>
                You are now ${status}.
            </div>
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
    
    // Memory usage monitoring (development only)
    monitorMemoryUsage() {
        if (!this.isDebugMode || !performance.memory) return;
        
        setInterval(() => {
            const memory = performance.memory;
            console.log(`💾 Memory Usage:`, {
                used: `${(memory.usedJSHeapSize / 1048576).toFixed(2)} MB`,
                total: `${(memory.totalJSHeapSize / 1048576).toFixed(2)} MB`,
                limit: `${(memory.jsHeapSizeLimit / 1048576).toFixed(2)} MB`
            });
        }, 30000); // Every 30 seconds
    }
}

// Initialize debug manager
document.addEventListener('DOMContentLoaded', () => {
    window.debugManager = new DebugManager();
    window.debugManager.monitorNetworkStatus();
    window.debugManager.monitorMemoryUsage();
});
```

---

## 🔍 Testing Strategy

### **Backend Testing**

#### **Unit Tests**
```python
# apps/employees/tests.py

from django.test import TestCase
from django.contrib.auth.models import User
from apps.employees.models import Employee
from utils.debug import debug_function

class EmployeeModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
    @debug_function
    def test_employee_creation(self):
        """Test employee model creation"""
        employee = Employee.objects.create(
            user=self.user,
            employee_id='EMP001',
            department='IT',
            position='Developer',
            hire_date='2024-01-01',
            salary=50000.00
        )
        
        self.assertEqual(employee.employee_id, 'EMP001')
        self.assertEqual(employee.department, 'IT')
        self.assertEqual(str(employee), 'testuser - EMP001')
    
    @debug_function
    def test_employee_salary_validation(self):
        """Test salary validation"""
        with self.assertRaises(Exception):
            Employee.objects.create(
                user=self.user,
                employee_id='EMP002',
                department='HR',
                position='Manager',
                hire_date='2024-01-01',
                salary=1000.00  # Below minimum
            )
```

#### **Integration Tests**
```python
# apps/authentication/tests.py

from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User

class AuthenticationAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            role='employee'
        )
    
    def test_login_success(self):
        """Test successful login"""
        url = '/api/auth/login/'
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access_token', response.data)
        self.assertIn('user', response.data)
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        url = '/api/auth/login/'
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('error', response.data)
```

### **Frontend Testing**

#### **JavaScript Unit Tests**
```javascript
// frontend/tests/validation.test.js

import { FormValidator } from '../static/js/validation.js';

describe('FormValidator', () => {
    let validator;
    
    beforeEach(() => {
        validator = new FormValidator();
    });
    
    test('should validate required fields', () => {
        const field = { value: '' };
        const isValid = validator.validateField(field, ['required']);
        
        expect(isValid).toBe(false);
        expect(field.classList.contains('is-invalid')).toBe(true);
    });
    
    test('should validate email format', () => {
        const field = { value: 'invalid-email' };
        const isValid = validator.validateField(field, ['email']);
        
        expect(isValid).toBe(false);
    });
    
    test('should validate phone number format', () => {
        const field = { value: '+1234567890' };
        const isValid = validator.validateField(field, ['phone']);
        
        expect(isValid).toBe(true);
    });
});
```

---

## 📊 Code Quality Tools

### **Pre-commit Hooks**
```bash
# .pre-commit-config.yaml

repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      - id: check-merge-conflict
  
  - repo: https://github.com/psf/black
    rev: 22.10.0
    hooks:
      - id: black
        language_version: python3
  
  - repo: https://github.com/pycqa/isort
    rev: 5.11.4
    hooks:
      - id: isort
        args: ["--profile", "black"]
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: [--max-line-length=88]
```

### **Code Quality Configuration**

#### **Flake8 Configuration**
```ini
# .flake8

[flake8]
max-line-length = 88
exclude = 
    .git,
    __pycache__,
    migrations,
    venv,
    .venv
ignore = 
    E203,  # whitespace before ':'
    W503   # line break before binary operator
per-file-ignores =
    __init__.py:F401
    tests/*:F401,F811
```

#### **Black Configuration**
```toml
# pyproject.toml

[tool.black]
line-length = 88
target-version = ['py38']
include = '\.pyi?$'
extend-exclude = '''
/(
  migrations
)/
'''
```

---

## 🚀 Deployment Workflow

### **CI/CD Pipeline**
```yaml
# .github/workflows/ci-cd.yml

name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:13
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-django
    
    - name: Run tests
      run: |
        pytest
      env:
        DATABASE_URL: postgres://postgres:postgres@localhost:5432/test_db
    
    - name: Run linting
      run: |
        flake8 .
        black --check .
        isort --check-only .
    
    - name: Run security checks
      run: |
        pip install bandit
        bandit -r .
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to production
      run: |
        # Deployment commands here
        echo "Deploying to production..."
```

This comprehensive Git workflow and debugging strategy ensures professional development practices, maintainable code, and reliable deployment processes for the Dayflow HRMS project.
