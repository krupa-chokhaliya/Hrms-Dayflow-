# Dayflow HRMS - Frontend UI Design

## 🎨 Technology Stack
- **HTML5**: Semantic markup structure
- **CSS3**: Modern styling with animations
- **Bootstrap 5**: Responsive framework
- **JavaScript (ES6+)**: Interactive functionality
- **Axios**: HTTP client for API calls
- **LocalStorage**: Offline data storage

## 🎯 Design Principles

### **User-Centered Design**
- **Intuitive Navigation**: Clear menu structure with logical grouping
- **Consistent Layout**: Uniform spacing, colors, and typography
- **Responsive Design**: Mobile-first approach with breakpoints
- **Accessibility**: WCAG 2.1 AA compliance
- **Performance**: Optimized loading and smooth interactions

### **Visual Hierarchy**
- **Primary Actions**: Prominent buttons with distinct colors
- **Secondary Actions**: Subtle buttons with clear labels
- **Information Architecture**: Logical grouping of related elements
- **Progressive Disclosure**: Show relevant information based on context

## 📱 Page Structure & Navigation

### **1. Login / Signup Pages**

#### **Login Page (`/login`)**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dayflow - Login</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="/static/css/custom.css" rel="stylesheet">
</head>
<body class="bg-light">
    <div class="container-fluid vh-100 d-flex align-items-center justify-content-center">
        <div class="row w-100">
            <div class="col-md-6 mx-auto">
                <div class="card shadow-lg">
                    <div class="card-body p-5">
                        <div class="text-center mb-4">
                            <img src="/static/images/logo.png" alt="Dayflow" class="mb-3" height="60">
                            <h2 class="fw-bold">Welcome Back</h2>
                            <p class="text-muted">Sign in to your Dayflow account</p>
                        </div>
                        
                        <form id="loginForm">
                            <div class="mb-3">
                                <label for="username" class="form-label">Username</label>
                                <div class="input-group">
                                    <span class="input-group-text"><i class="bi bi-person"></i></span>
                                    <input type="text" class="form-control" id="username" required>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <label for="password" class="form-label">Password</label>
                                <div class="input-group">
                                    <span class="input-group-text"><i class="bi bi-lock"></i></span>
                                    <input type="password" class="form-control" id="password" required>
                                    <button class="btn btn-outline-secondary" type="button" id="togglePassword">
                                        <i class="bi bi-eye"></i>
                                    </button>
                                </div>
                            </div>
                            
                            <div class="mb-3 form-check">
                                <input type="checkbox" class="form-check-input" id="rememberMe">
                                <label class="form-check-label" for="rememberMe">Remember me</label>
                            </div>
                            
                            <button type="submit" class="btn btn-primary w-100 py-2">
                                <span class="spinner-border spinner-border-sm d-none" id="loginSpinner"></span>
                                Sign In
                            </button>
                        </form>
                        
                        <div class="text-center mt-4">
                            <p>Don't have an account? <a href="/signup">Sign up</a></p>
                            <p><a href="/forgot-password" class="text-muted">Forgot password?</a></p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
```

#### **Signup Page (`/signup`)**
```html
<!-- Similar structure with additional fields -->
<div class="mb-3">
    <label for="email" class="form-label">Email Address</label>
    <input type="email" class="form-control" id="email" required>
</div>

<div class="row">
    <div class="col-md-6 mb-3">
        <label for="firstName" class="form-label">First Name</label>
        <input type="text" class="form-control" id="firstName" required>
    </div>
    <div class="col-md-6 mb-3">
        <label for="lastName" class="form-label">Last Name</label>
        <input type="text" class="form-control" id="lastName" required>
    </div>
</div>

<div class="mb-3">
    <label for="role" class="form-label">Role</label>
    <select class="form-select" id="role" required>
        <option value="">Select Role</option>
        <option value="employee">Employee</option>
        <option value="admin">Administrator</option>
    </select>
</div>
```

### **2. Dashboard Pages**

#### **Admin Dashboard (`/admin/dashboard`)**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin Dashboard - Dayflow</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css" rel="stylesheet">
    <link href="/static/css/custom.css" rel="stylesheet">
</head>
<body>
    <!-- Navigation -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary sticky-top">
        <div class="container-fluid">
            <a class="navbar-brand" href="#">
                <img src="/static/images/logo.png" alt="Dayflow" height="30">
                Dayflow
            </a>
            
            <div class="navbar-nav ms-auto">
                <div class="nav-item dropdown">
                    <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                        <i class="bi bi-person-circle"></i> Admin User
                    </a>
                    <ul class="dropdown-menu">
                        <li><a class="dropdown-item" href="/profile">Profile</a></li>
                        <li><a class="dropdown-item" href="/settings">Settings</a></li>
                        <li><hr class="dropdown-divider"></li>
                        <li><a class="dropdown-item" href="#" onclick="logout()">Logout</a></li>
                    </ul>
                </div>
            </div>
        </div>
    </nav>

    <div class="container-fluid">
        <div class="row">
            <!-- Sidebar -->
            <nav class="col-md-3 col-lg-2 d-md-block bg-light sidebar">
                <div class="position-sticky pt-3">
                    <ul class="nav flex-column">
                        <li class="nav-item">
                            <a class="nav-link active" href="/admin/dashboard">
                                <i class="bi bi-speedometer2"></i> Dashboard
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/admin/employees">
                                <i class="bi bi-people"></i> Employees
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/admin/attendance">
                                <i class="bi bi-clock-history"></i> Attendance
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/admin/leaves">
                                <i class="bi bi-calendar-x"></i> Leave Management
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/admin/payroll">
                                <i class="bi bi-currency-dollar"></i> Payroll
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/admin/reports">
                                <i class="bi bi-graph-up"></i> Reports
                            </a>
                        </li>
                    </ul>
                </div>
            </nav>

            <!-- Main Content -->
            <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4">
                <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
                    <h1 class="h2">Dashboard</h1>
                    <div class="btn-toolbar mb-2 mb-md-0">
                        <div class="btn-group me-2">
                            <button type="button" class="btn btn-sm btn-outline-secondary">Export</button>
                        </div>
                    </div>
                </div>

                <!-- Statistics Cards -->
                <div class="row mb-4">
                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-primary shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row no-gutters align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-primary text-uppercase mb-1">
                                            Total Employees
                                        </div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800" id="totalEmployees">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="bi bi-people fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-success shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row no-gutters align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-success text-uppercase mb-1">
                                            Present Today
                                        </div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800" id="presentToday">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="bi bi-check-circle fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-info shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row no-gutters align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-info text-uppercase mb-1">
                                            Pending Leaves
                                        </div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800" id="pendingLeaves">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="bi bi-calendar-check fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-warning shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row no-gutters align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-warning text-uppercase mb-1">
                                            This Month Payroll
                                        </div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800" id="monthlyPayroll">$0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="bi bi-currency-dollar fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Charts Section -->
                <div class="row">
                    <div class="col-lg-8">
                        <div class="card shadow mb-4">
                            <div class="card-header py-3">
                                <h6 class="m-0 font-weight-bold text-primary">Attendance Overview</h6>
                            </div>
                            <div class="card-body">
                                <canvas id="attendanceChart"></canvas>
                            </div>
                        </div>
                    </div>

                    <div class="col-lg-4">
                        <div class="card shadow mb-4">
                            <div class="card-header py-3">
                                <h6 class="m-0 font-weight-bold text-primary">Department Distribution</h6>
                            </div>
                            <div class="card-body">
                                <canvas id="departmentChart"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Recent Activities -->
                <div class="card shadow mb-4">
                    <div class="card-header py-3">
                        <h6 class="m-0 font-weight-bold text-primary">Recent Activities</h6>
                    </div>
                    <div class="card-body">
                        <div class="table-responsive">
                            <table class="table table-bordered" id="recentActivities">
                                <thead>
                                    <tr>
                                        <th>Employee</th>
                                        <th>Action</th>
                                        <th>Time</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <!-- Populated by JavaScript -->
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    </div>
</body>
</html>
```

#### **Employee Dashboard (`/employee/dashboard`)**
```html
<!-- Similar structure but with employee-specific widgets -->
<div class="row mb-4">
    <div class="col-md-4 mb-4">
        <div class="card bg-primary text-white">
            <div class="card-body">
                <h5 class="card-title">My Attendance</h5>
                <p class="card-text">Present: <span id="myPresentDays">0</span> days</p>
                <a href="/employee/attendance" class="btn btn-light">View Details</a>
            </div>
        </div>
    </div>
    
    <div class="col-md-4 mb-4">
        <div class="card bg-success text-white">
            <div class="card-body">
                <h5 class="card-title">Leave Balance</h5>
                <p class="card-text">Available: <span id="myLeaveBalance">0</span> days</p>
                <a href="/employee/leaves" class="btn btn-light">Request Leave</a>
            </div>
        </div>
    </div>
    
    <div class="col-md-4 mb-4">
        <div class="card bg-info text-white">
            <div class="card-body">
                <h5 class="card-title">Current Salary</h5>
                <p class="card-text">$<span id="mySalary">0</span>/month</p>
                <a href="/employee/payroll" class="btn btn-light">View Payslip</a>
            </div>
        </div>
    </div>
</div>

<!-- Quick Actions -->
<div class="card">
    <div class="card-header">
        <h5>Quick Actions</h5>
    </div>
    <div class="card-body">
        <div class="row">
            <div class="col-md-3 mb-3">
                <button class="btn btn-success w-100" onclick="checkIn()">
                    <i class="bi bi-box-arrow-in-right"></i> Check In
                </button>
            </div>
            <div class="col-md-3 mb-3">
                <button class="btn btn-warning w-100" onclick="checkOut()">
                    <i class="bi bi-box-arrow-right"></i> Check Out
                </button>
            </div>
            <div class="col-md-3 mb-3">
                <button class="btn btn-primary w-100" onclick="requestLeave()">
                    <i class="bi bi-calendar-plus"></i> Request Leave
                </button>
            </div>
            <div class="col-md-3 mb-3">
                <button class="btn btn-info w-100" onclick="openChatbot()">
                    <i class="bi bi-chat-dots"></i> HR Assistant
                </button>
            </div>
        </div>
    </div>
</div>
```

### **3. Employee Management Pages**

#### **Employee List (`/admin/employees`)**
```html
<div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pt-3 pb-2 mb-3 border-bottom">
    <h1 class="h2">Employee Management</h1>
    <div class="btn-toolbar mb-2 mb-md-0">
        <button type="button" class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addEmployeeModal">
            <i class="bi bi-plus-circle"></i> Add Employee
        </button>
    </div>
</div>

<!-- Search and Filter -->
<div class="row mb-3">
    <div class="col-md-4">
        <input type="text" class="form-control" id="searchEmployee" placeholder="Search employees...">
    </div>
    <div class="col-md-3">
        <select class="form-select" id="departmentFilter">
            <option value="">All Departments</option>
            <option value="IT">IT</option>
            <option value="HR">HR</option>
            <option value="Finance">Finance</option>
        </select>
    </div>
    <div class="col-md-3">
        <select class="form-select" id="statusFilter">
            <option value="">All Status</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
        </select>
    </div>
    <div class="col-md-2">
        <button class="btn btn-outline-secondary w-100" onclick="filterEmployees()">Filter</button>
    </div>
</div>

<!-- Employee Table -->
<div class="card shadow">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover" id="employeeTable">
                <thead class="table-light">
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Department</th>
                        <th>Position</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    <!-- Populated by JavaScript -->
                </tbody>
            </table>
        </div>
        
        <!-- Pagination -->
        <nav aria-label="Employee pagination">
            <ul class="pagination justify-content-center" id="employeePagination">
                <!-- Populated by JavaScript -->
            </ul>
        </nav>
    </div>
</div>

<!-- Add Employee Modal -->
<div class="modal fade" id="addEmployeeModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title">Add New Employee</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <form id="addEmployeeForm">
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label for="empFirstName" class="form-label">First Name</label>
                            <input type="text" class="form-control" id="empFirstName" required>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label for="empLastName" class="form-label">Last Name</label>
                            <input type="text" class="form-control" id="empLastName" required>
                        </div>
                    </div>
                    
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label for="empEmail" class="form-label">Email</label>
                            <input type="email" class="form-control" id="empEmail" required>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label for="empPhone" class="form-label">Phone</label>
                            <input type="tel" class="form-control" id="empPhone">
                        </div>
                    </div>
                    
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label for="empDepartment" class="form-label">Department</label>
                            <select class="form-select" id="empDepartment" required>
                                <option value="">Select Department</option>
                                <option value="IT">IT</option>
                                <option value="HR">HR</option>
                                <option value="Finance">Finance</option>
                                <option value="Marketing">Marketing</option>
                            </select>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label for="empPosition" class="form-label">Position</label>
                            <input type="text" class="form-control" id="empPosition" required>
                        </div>
                    </div>
                    
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label for="empSalary" class="form-label">Salary</label>
                            <input type="number" class="form-control" id="empSalary" step="0.01" required>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label for="empHireDate" class="form-label">Hire Date</label>
                            <input type="date" class="form-control" id="empHireDate" required>
                        </div>
                    </div>
                    
                    <div class="mb-3">
                        <label for="empAddress" class="form-label">Address</label>
                        <textarea class="form-control" id="empAddress" rows="3"></textarea>
                    </div>
                </form>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                <button type="button" class="btn btn-primary" onclick="addEmployee()">Add Employee</button>
            </div>
        </div>
    </div>
</div>
```

### **4. Attendance Management**

#### **Attendance Page (`/admin/attendance`)**
```html
<div class="card">
    <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Attendance Records</h5>
        <div>
            <input type="date" class="form-control d-inline-block w-auto" id="attendanceDate">
            <button class="btn btn-primary ms-2" onclick="loadAttendance()">Load</button>
        </div>
    </div>
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Employee</th>
                        <th>Check In</th>
                        <th>Check Out</th>
                        <th>Hours</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody id="attendanceTableBody">
                    <!-- Populated by JavaScript -->
                </tbody>
            </table>
        </div>
    </div>
</div>
```

### **5. Leave Management**

#### **Leave Request Page (`/employee/leaves`)**
```html
<div class="row">
    <div class="col-md-8">
        <div class="card">
            <div class="card-header">
                <h5>Request Leave</h5>
            </div>
            <div class="card-body">
                <form id="leaveRequestForm">
                    <div class="mb-3">
                        <label for="leaveType" class="form-label">Leave Type</label>
                        <select class="form-select" id="leaveType" required>
                            <option value="">Select Leave Type</option>
                            <option value="sick">Sick Leave</option>
                            <option value="casual">Casual Leave</option>
                            <option value="annual">Annual Leave</option>
                        </select>
                    </div>
                    
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label for="startDate" class="form-label">Start Date</label>
                            <input type="date" class="form-control" id="startDate" required>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label for="endDate" class="form-label">End Date</label>
                            <input type="date" class="form-control" id="endDate" required>
                        </div>
                    </div>
                    
                    <div class="mb-3">
                        <label for="leaveReason" class="form-label">Reason</label>
                        <textarea class="form-control" id="leaveReason" rows="4" required></textarea>
                    </div>
                    
                    <div class="mb-3">
                        <label for="leaveAttachment" class="form-label">Attachment (Optional)</label>
                        <input type="file" class="form-control" id="leaveAttachment">
                    </div>
                    
                    <button type="submit" class="btn btn-primary">Submit Request</button>
                </form>
            </div>
        </div>
    </div>
    
    <div class="col-md-4">
        <div class="card">
            <div class="card-header">
                <h5>Leave Balance</h5>
            </div>
            <div class="card-body">
                <div id="leaveBalanceInfo">
                    <!-- Populated by JavaScript -->
                </div>
            </div>
        </div>
        
        <div class="card mt-3">
            <div class="card-header">
                <h5>Recent Requests</h5>
            </div>
            <div class="card-body">
                <div id="recentLeaveRequests">
                    <!-- Populated by JavaScript -->
                </div>
            </div>
        </div>
    </div>
</div>
```

### **6. AI Chatbot Interface**

#### **HR Chatbot (`/chatbot`)**
```html
<div class="container-fluid vh-100">
    <div class="row h-100">
        <div class="col-md-8 mx-auto">
            <div class="card h-100">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">
                        <i class="bi bi-robot"></i> HR Assistant
                    </h5>
                </div>
                <div class="card-body d-flex flex-column">
                    <div class="flex-grow-1 overflow-auto mb-3" id="chatMessages">
                        <div class="text-center text-muted mb-3">
                            <i class="bi bi-chat-dots fa-3x"></i>
                            <p>Ask me anything about HR policies, leave procedures, or company information!</p>
                        </div>
                    </div>
                    
                    <div class="input-group">
                        <input type="text" class="form-control" id="chatInput" placeholder="Type your message...">
                        <button class="btn btn-primary" onclick="sendMessage()">
                            <i class="bi bi-send"></i> Send
                        </button>
                    </div>
                    
                    <!-- Quick Actions -->
                    <div class="mt-3">
                        <div class="btn-group w-100" role="group">
                            <button type="button" class="btn btn-outline-primary btn-sm" onclick="quickQuestion('leave policy')">Leave Policy</button>
                            <button type="button" class="btn btn-outline-primary btn-sm" onclick="quickQuestion('salary')">Salary Info</button>
                            <button type="button" class="btn btn-outline-primary btn-sm" onclick="quickQuestion('holidays')">Holidays</button>
                            <button type="button" class="btn btn-outline-primary btn-sm" onclick="quickQuestion('benefits')">Benefits</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
```

## 🎨 Custom CSS Styling

### **Custom CSS (`/static/css/custom.css`)**
```css
/* Custom Variables */
:root {
    --primary-color: #007bff;
    --secondary-color: #6c757d;
    --success-color: #28a745;
    --warning-color: #ffc107;
    --danger-color: #dc3545;
    --info-color: #17a2b8;
    --light-color: #f8f9fa;
    --dark-color: #343a40;
}

/* Global Styles */
body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #f5f5f5;
}

/* Sidebar Styles */
.sidebar {
    min-height: calc(100vh - 56px);
    box-shadow: inset -1px 0 0 rgba(0, 0, 0, .1);
}

.sidebar .nav-link {
    color: #333;
    padding: 0.75rem 1rem;
    border-radius: 0.375rem;
    margin: 0.125rem 0;
    transition: all 0.3s ease;
}

.sidebar .nav-link:hover {
    background-color: rgba(0, 123, 255, 0.1);
    color: var(--primary-color);
}

.sidebar .nav-link.active {
    background-color: var(--primary-color);
    color: white;
}

/* Card Styles */
.card {
    border: none;
    border-radius: 0.5rem;
    box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
    transition: box-shadow 0.15s ease-in-out;
}

.card:hover {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
}

/* Border Left Cards */
.border-left-primary {
    border-left: 0.25rem solid var(--primary-color) !important;
}

.border-left-success {
    border-left: 0.25rem solid var(--success-color) !important;
}

.border-left-info {
    border-left: 0.25rem solid var(--info-color) !important;
}

.border-left-warning {
    border-left: 0.25rem solid var(--warning-color) !important;
}

/* Button Styles */
.btn {
    border-radius: 0.375rem;
    font-weight: 500;
    transition: all 0.2s ease-in-out;
}

.btn:hover {
    transform: translateY(-1px);
}

/* Table Styles */
.table {
    background-color: white;
}

.table th {
    border-top: none;
    font-weight: 600;
    color: var(--dark-color);
}

/* Form Styles */
.form-control, .form-select {
    border-radius: 0.375rem;
    border: 1px solid #ced4da;
    transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
}

.form-control:focus, .form-select:focus {
    border-color: var(--primary-color);
    box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
}

/* Loading Spinner */
.spinner-border-sm {
    width: 1rem;
    height: 1rem;
}

/* Chat Styles */
.chat-message {
    margin-bottom: 1rem;
    padding: 0.75rem;
    border-radius: 0.5rem;
    max-width: 80%;
}

.chat-message.user {
    background-color: var(--primary-color);
    color: white;
    margin-left: auto;
}

.chat-message.bot {
    background-color: #e9ecef;
    color: #333;
}

/* Responsive Design */
@media (max-width: 768px) {
    .sidebar {
        position: fixed;
        top: 56px;
        left: -250px;
        width: 250px;
        height: calc(100vh - 56px);
        z-index: 1000;
        transition: left 0.3s ease;
    }
    
    .sidebar.show {
        left: 0;
    }
    
    main {
        margin-left: 0 !important;
    }
}

/* Animation Classes */
.fade-in {
    animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

.slide-up {
    animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
    from {
        transform: translateY(20px);
        opacity: 0;
    }
    to {
        transform: translateY(0);
        opacity: 1;
    }
}

/* Status Badges */
.badge {
    font-size: 0.75em;
    padding: 0.375rem 0.75rem;
}

/* Notification Styles */
.notification-item {
    padding: 0.75rem;
    border-bottom: 1px solid #e9ecef;
    cursor: pointer;
    transition: background-color 0.2s ease;
}

.notification-item:hover {
    background-color: #f8f9fa;
}

.notification-item.unread {
    background-color: #e3f2fd;
    border-left: 3px solid var(--primary-color);
}
```

## 📱 Responsive Design Breakpoints

### **Mobile Devices (< 768px)**
- Collapsible sidebar with hamburger menu
- Stacked card layouts
- Simplified navigation
- Touch-friendly buttons and inputs

### **Tablet Devices (768px - 1024px)**
- Horizontal scrolling for wide tables
- Adjusted grid layouts
- Optimized form layouts

### **Desktop Devices (> 1024px)**
- Full sidebar navigation
- Multi-column layouts
- Hover states and transitions
- Maximum content utilization

## 🔄 User Journey Flow

### **Authentication Flow**
1. **Login Page** → Validate credentials → Redirect to appropriate dashboard
2. **Signup Page** → Create account → Send verification → Login

### **Admin User Journey**
1. **Dashboard** → Overview statistics → Navigate to specific modules
2. **Employee Management** → Add/Edit/View employees → Manage permissions
3. **Attendance Overview** → Monitor attendance → Generate reports
4. **Leave Approval** → Review requests → Approve/Reject → Notify employees
5. **Payroll Management** → Generate payroll → Process payments → Generate reports

### **Employee User Journey**
1. **Dashboard** → View personal statistics → Quick actions
2. **Profile Management** → Update personal information
3. **Attendance** → Check-in/Check-out → View history
4. **Leave Requests** → Request leave → Track status
5. **Payroll** → View salary → Download payslips

This frontend design provides a comprehensive, responsive, and user-friendly interface for the Dayflow HRMS system, following modern web design principles and best practices.
