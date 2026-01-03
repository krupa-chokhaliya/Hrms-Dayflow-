# Dayflow HRMS - Backend API Design

## 🔧 Technology Stack
- **Framework**: Django REST Framework (DRF)
- **Authentication**: JWT (JSON Web Tokens)
- **Database**: SQLite with Django ORM
- **Validation**: Django validators + DRF serializers

## 📡 API Endpoints Specification

### **1. Authentication API**

#### **User Registration**
```
POST /api/auth/register/
Purpose: Create new user account
Authorization: Public
Request Body:
{
    "username": "string",
    "email": "string",
    "password": "string",
    "first_name": "string",
    "last_name": "string",
    "role": "admin|employee"
}
Response:
{
    "success": true,
    "message": "User registered successfully",
    "user_id": "integer"
}
Database Interaction: Create User record
```

#### **User Login**
```
POST /api/auth/login/
Purpose: Authenticate user and return JWT token
Authorization: Public
Request Body:
{
    "username": "string",
    "password": "string"
}
Response:
{
    "success": true,
    "token": "jwt_token",
    "user": {
        "id": "integer",
        "username": "string",
        "role": "string",
        "first_name": "string"
    }
}
Database Interaction: Validate user credentials
```

#### **Token Refresh**
```
POST /api/auth/refresh/
Purpose: Refresh JWT token
Authorization: JWT token required
Request Body:
{
    "refresh_token": "string"
}
Response:
{
    "success": true,
    "access_token": "new_jwt_token"
}
Database Interaction: Validate refresh token
```

#### **Logout**
```
POST /api/auth/logout/
Purpose: Invalidate user session
Authorization: JWT token required
Response:
{
    "success": true,
    "message": "Logged out successfully"
}
Database Interaction: Blacklist token
```

### **2. Employee Management API**

#### **Get Employee List**
```
GET /api/employees/
Purpose: Retrieve all employees (Admin only)
Authorization: Admin role required
Query Parameters:
- page: integer (pagination)
- search: string (search by name/email)
- department: string (filter by department)
Response:
{
    "count": "integer",
    "results": [
        {
            "id": "integer",
            "user": {
                "username": "string",
                "email": "string",
                "first_name": "string",
                "last_name": "string"
            },
            "employee_id": "string",
            "department": "string",
            "position": "string",
            "hire_date": "date",
            "salary": "decimal",
            "is_active": "boolean"
        }
    ]
}
Database Interaction: SELECT with JOIN User table
```

#### **Create Employee**
```
POST /api/employees/
Purpose: Add new employee (Admin only)
Authorization: Admin role required
Request Body:
{
    "user": "integer",
    "employee_id": "string",
    "department": "string",
    "position": "string",
    "hire_date": "date",
    "salary": "decimal",
    "phone": "string",
    "address": "string"
}
Response:
{
    "success": true,
    "employee": {
        "id": "integer",
        "employee_id": "string",
        "department": "string"
    }
}
Database Interaction: INSERT into Employee table
```

#### **Update Employee**
```
PUT /api/employees/{id}/
Purpose: Update employee details (Admin only)
Authorization: Admin role required
Request Body: Same as Create Employee
Response:
{
    "success": true,
    "employee": "updated_employee_object"
}
Database Interaction: UPDATE Employee table
```

#### **Get Employee Profile**
```
GET /api/employees/profile/
Purpose: Get current user's profile
Authorization: JWT token required
Response:
{
    "id": "integer",
    "user": "user_object",
    "employee_id": "string",
    "department": "string",
    "position": "string",
    "hire_date": "date",
    "salary": "decimal"
}
Database Interaction: SELECT by user_id
```

### **3. Attendance API**

#### **Check In**
```
POST /api/attendance/check-in/
Purpose: Record employee check-in
Authorization: JWT token required
Request Body:
{
    "location": "string",
    "notes": "string"
}
Response:
{
    "success": true,
    "attendance": {
        "id": "integer",
        "employee": "integer",
        "check_in": "datetime",
        "location": "string",
        "status": "present"
    }
}
Database Interaction: INSERT into Attendance table
```

#### **Check Out**
```
POST /api/attendance/check-out/
Purpose: Record employee check-out
Authorization: JWT token required
Response:
{
    "success": true,
    "attendance": {
        "id": "integer",
        "check_out": "datetime",
        "total_hours": "decimal"
    }
}
Database Interaction: UPDATE Attendance record
```

#### **Get Attendance History**
```
GET /api/attendance/history/
Purpose: Get attendance records
Authorization: JWT token required
Query Parameters:
- start_date: date
- end_date: date
- employee_id: integer (Admin only)
Response:
{
    "results": [
        {
            "id": "integer",
            "employee": "employee_object",
            "date": "date",
            "check_in": "datetime",
            "check_out": "datetime",
            "total_hours": "decimal",
            "status": "present|absent|late"
        }
    ]
}
Database Interaction: SELECT with date filtering
```

#### **Get Attendance Summary**
```
GET /api/attendance/summary/
Purpose: Get monthly attendance summary
Authorization: JWT token required
Query Parameters:
- month: integer
- year: integer
Response:
{
    "total_days": "integer",
    "present_days": "integer",
    "absent_days": "integer",
    "late_days": "integer",
    "total_hours": "decimal"
}
Database Interaction: Aggregate queries
```

### **4. Leave Management API**

#### **Request Leave**
```
POST /api/leaves/request/
Purpose: Submit leave request
Authorization: JWT token required
Request Body:
{
    "leave_type": "sick|casual|annual",
    "start_date": "date",
    "end_date": "date",
    "reason": "string",
    "attachment": "file"
}
Response:
{
    "success": true,
    "leave_request": {
        "id": "integer",
        "status": "pending",
        "days_requested": "integer"
    }
}
Database Interaction: INSERT into Leave table
```

#### **Get Leave Requests**
```
GET /api/leaves/
Purpose: Get leave requests
Authorization: JWT token required
Query Parameters:
- status: pending|approved|rejected
- employee_id: integer (Admin only)
Response:
{
    "results": [
        {
            "id": "integer",
            "employee": "employee_object",
            "leave_type": "string",
            "start_date": "date",
            "end_date": "date",
            "status": "string",
            "reason": "string"
        }
    ]
}
Database Interaction: SELECT with filtering
```

#### **Approve/Reject Leave**
```
PUT /api/leaves/{id}/action/
Purpose: Approve or reject leave (Admin only)
Authorization: Admin role required
Request Body:
{
    "action": "approve|reject",
    "comments": "string"
}
Response:
{
    "success": true,
    "leave_request": "updated_leave_object"
}
Database Interaction: UPDATE Leave table
```

#### **Get Leave Balance**
```
GET /api/leaves/balance/
Purpose: Get employee leave balance
Authorization: JWT token required
Response:
{
    "annual_leave": {
        "total": "integer",
        "used": "integer",
        "remaining": "integer"
    },
    "sick_leave": {
        "total": "integer",
        "used": "integer",
        "remaining": "integer"
    },
    "casual_leave": {
        "total": "integer",
        "used": "integer",
        "remaining": "integer"
    }
}
Database Interaction: Aggregate calculations
```

### **5. Payroll API**

#### **Get Payroll Records**
```
GET /api/payroll/
Purpose: Get payroll information
Authorization: JWT token required
Query Parameters:
- month: integer
- year: integer
- employee_id: integer (Admin only)
Response:
{
    "results": [
        {
            "id": "integer",
            "employee": "employee_object",
            "month": "integer",
            "year": "integer",
            "basic_salary": "decimal",
            "allowances": "decimal",
            "deductions": "decimal",
            "net_salary": "decimal",
            "payment_date": "date",
            "status": "paid|pending"
        }
    ]
}
Database Interaction: SELECT with filtering
```

#### **Generate Payroll**
```
POST /api/payroll/generate/
Purpose: Generate monthly payroll (Admin only)
Authorization: Admin role required
Request Body:
{
    "month": "integer",
    "year": "integer",
    "employees": ["integer_array"]
}
Response:
{
    "success": true,
    "message": "Payroll generated for X employees",
    "payroll_ids": ["integer_array"]
}
Database Interaction: INSERT into Payroll table
```

#### **Get Payslip**
```
GET /api/payroll/payslip/{id}/
Purpose: Download payslip
Authorization: JWT token required (own payslip or admin)
Response: PDF file download
Database Interaction: SELECT payroll details
```

### **6. Notifications API**

#### **Get Notifications**
```
GET /api/notifications/
Purpose: Get user notifications
Authorization: JWT token required
Query Parameters:
- is_read: boolean
Response:
{
    "results": [
        {
            "id": "integer",
            "title": "string",
            "message": "string",
            "type": "info|warning|success|error",
            "is_read": "boolean",
            "created_at": "datetime"
        }
    ]
}
Database Interaction: SELECT by user_id
```

#### **Mark as Read**
```
PUT /api/notifications/{id}/read/
Purpose: Mark notification as read
Authorization: JWT token required
Response:
{
    "success": true,
    "message": "Notification marked as read"
}
Database Interaction: UPDATE Notification table
```

#### **Create Notification**
```
POST /api/notifications/
Purpose: Create notification (System/Admin)
Authorization: Admin or System
Request Body:
{
    "title": "string",
    "message": "string",
    "type": "string",
    "users": ["integer_array"]
}
Response:
{
    "success": true,
    "notification_id": "integer"
}
Database Interaction: INSERT into Notification table
```

### **7. AI Features API**

#### **HR Chatbot**
```
POST /api/ai/chatbot/
Purpose: Get HR-related assistance
Authorization: JWT token required
Request Body:
{
    "query": "string",
    "context": "string"
}
Response:
{
    "success": true,
    "response": "string",
    "suggestions": ["string_array"],
    "data_fetched": "object"
}
Database Interaction: SELECT relevant data based on query
```

#### **Leave Prediction**
```
GET /api/ai/leave-prediction/
Purpose: Predict leave approval probability
Authorization: JWT token required
Query Parameters:
- leave_type: string
- days: integer
Response:
{
    "success": true,
    "probability": "decimal",
    "factors": {
        "team_workload": "string",
        "past_attendance": "string",
        "leave_balance": "string"
    },
    "recommendation": "string"
}
Database Interaction: Analyze historical data
```

## 🔐 Authorization Rules

### **Role-Based Access Control**
- **Admin**: Full access to all endpoints
- **Employee**: Limited access to own data only
- **Public**: Only authentication endpoints

### **JWT Token Structure**
```json
{
    "user_id": "integer",
    "username": "string",
    "role": "string",
    "exp": "timestamp",
    "iat": "timestamp"
}
```

### **Permission Levels**
1. **Public**: No authentication required
2. **Authenticated**: Valid JWT token required
3. **Owner**: Can only access own data
4. **Admin**: Full administrative access

## 📊 Database Interaction Patterns

### **CRUD Operations**
- **Create**: POST with validation
- **Read**: GET with filtering and pagination
- **Update**: PUT/PATCH with authorization
- **Delete**: Soft delete with audit trail

### **Query Optimization**
- Use `select_related()` for foreign keys
- Use `prefetch_related()` for many-to-many
- Implement database indexing on frequently queried fields
- Use pagination for large datasets

### **Transaction Management**
- Use `@transaction.atomic` for multi-table operations
- Implement rollback mechanisms
- Log all database operations for audit

## 🚀 Performance Considerations

### **Caching Strategy**
- Cache frequently accessed data (user profiles, permissions)
- Use Redis for session storage
- Implement query result caching

### **Rate Limiting**
- Implement API rate limiting per user
- Different limits for different user roles
- Prevent brute force attacks

### **Database Optimization**
- Proper indexing on foreign keys and search fields
- Use database connection pooling
- Implement read replicas for heavy read operations

This API design follows RESTful principles, implements proper security measures, and provides a solid foundation for the Dayflow HRMS application.
