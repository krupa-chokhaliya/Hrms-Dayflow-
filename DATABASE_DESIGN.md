# Dayflow HRMS - Database Design

## 🗄️ Database Choice: SQLite

### **Why SQLite for Dayflow HRMS?**
- **Zero Configuration**: No database server setup required
- **Self-Contained**: Single file database, perfect for local development
- **ACID Compliant**: Full transaction support
- **Portable**: Easy backup and migration
- **Beginner Friendly**: Simple to understand and debug
- **Performance**: Excellent for small to medium HRMS applications
- **Cost Effective**: No licensing costs

### **When to Scale Up**
- For >1000 employees, consider PostgreSQL
- For multi-location deployments, consider MySQL
- For high-concurrency scenarios, consider enterprise databases

## 📊 Database Schema Design

### **Entity Relationship Diagram (ERD) Overview**
```
User (1) -----> (1) Employee
Employee (1) --> (N) Attendance
Employee (1) --> (N) Leave
Employee (1) --> (N) Payroll
User (1) -----> (N) Notification
```

## 📋 Table Structures

### **1. User Table (Extended Django User)**
```sql
CREATE TABLE auth_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(150) UNIQUE NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    password VARCHAR(128) NOT NULL,
    is_staff BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    date_joined DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    role VARCHAR(20) DEFAULT 'employee' CHECK (role IN ('admin', 'employee')),
    phone VARCHAR(20),
    profile_image VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_user_username ON auth_user(username);
CREATE INDEX idx_user_email ON auth_user(email);
CREATE INDEX idx_user_role ON auth_user(role);
```

### **2. Employee Table**
```sql
CREATE TABLE employees_employee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    employee_id VARCHAR(20) UNIQUE NOT NULL,
    department VARCHAR(50) NOT NULL,
    position VARCHAR(100) NOT NULL,
    hire_date DATE NOT NULL,
    salary DECIMAL(10,2) NOT NULL,
    phone VARCHAR(20),
    address TEXT,
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    date_of_birth DATE,
    gender VARCHAR(10) CHECK (gender IN ('male', 'female', 'other')),
    marital_status VARCHAR(20) CHECK (marital_status IN ('single', 'married', 'divorced', 'widowed')),
    employment_type VARCHAR(20) DEFAULT 'full_time' CHECK (employment_type IN ('full_time', 'part_time', 'contract', 'intern')),
    work_location VARCHAR(100),
    manager_id INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE,
    FOREIGN KEY (manager_id) REFERENCES employees_employee(id) ON DELETE SET NULL
);

-- Indexes for performance
CREATE INDEX idx_employee_user_id ON employees_employee(user_id);
CREATE INDEX idx_employee_employee_id ON employees_employee(employee_id);
CREATE INDEX idx_employee_department ON employees_employee(department);
CREATE INDEX idx_employee_manager_id ON employees_employee(manager_id);
```

### **3. Attendance Table**
```sql
CREATE TABLE attendance_attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    date DATE NOT NULL,
    check_in TIME,
    check_out TIME,
    total_hours DECIMAL(4,2),
    location VARCHAR(200),
    check_in_location VARCHAR(200),
    check_out_location VARCHAR(200),
    status VARCHAR(20) DEFAULT 'present' CHECK (status IN ('present', 'absent', 'late', 'half_day', 'leave')),
    notes TEXT,
    approved_by INTEGER,
    approved_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employee_id) REFERENCES employees_employee(id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES auth_user(id) ON DELETE SET NULL,
    
    UNIQUE(employee_id, date)
);

-- Indexes for performance
CREATE INDEX idx_attendance_employee_id ON attendance_attendance(employee_id);
CREATE INDEX idx_attendance_date ON attendance_attendance(date);
CREATE INDEX idx_attendance_status ON attendance_attendance(status);
CREATE INDEX idx_attendance_employee_date ON attendance_attendance(employee_id, date);
```

### **4. Leave Table**
```sql
CREATE TABLE leaves_leave (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    leave_type VARCHAR(20) NOT NULL CHECK (leave_type IN ('sick', 'casual', 'annual', 'maternity', 'paternity', 'unpaid')),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    days_requested INTEGER NOT NULL,
    reason TEXT,
    attachment VARCHAR(100),
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    approved_by INTEGER,
    approved_at DATETIME,
    rejection_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employee_id) REFERENCES employees_employee(id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES auth_user(id) ON DELETE SET NULL
);

-- Indexes for performance
CREATE INDEX idx_leave_employee_id ON leaves_leave(employee_id);
CREATE INDEX idx_leave_status ON leaves_leave(status);
CREATE INDEX idx_leave_dates ON leaves_leave(start_date, end_date);
CREATE INDEX idx_leave_type ON leaves_leave(leave_type);
```

### **5. Leave Balance Table**
```sql
CREATE TABLE leaves_leavebalance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL UNIQUE,
    leave_type VARCHAR(20) NOT NULL,
    total_days INTEGER DEFAULT 0,
    used_days INTEGER DEFAULT 0,
    remaining_days INTEGER GENERATED ALWAYS AS (total_days - used_days) STORED,
    year INTEGER NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employee_id) REFERENCES employees_employee(id) ON DELETE CASCADE,
    UNIQUE(employee_id, leave_type, year)
);

-- Indexes for performance
CREATE INDEX idx_leavebalance_employee_id ON leaves_leavebalance(employee_id);
CREATE INDEX idx_leavebalance_year ON leaves_leavebalance(year);
```

### **6. Payroll Table**
```sql
CREATE TABLE payroll_payroll (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    year INTEGER NOT NULL,
    basic_salary DECIMAL(10,2) NOT NULL,
    hra DECIMAL(10,2) DEFAULT 0,
    da DECIMAL(10,2) DEFAULT 0,
    special_allowance DECIMAL(10,2) DEFAULT 0,
    total_allowances DECIMAL(10,2) GENERATED ALWAYS AS (hra + da + special_allowance) STORED,
    pf_deduction DECIMAL(10,2) DEFAULT 0,
    tax_deduction DECIMAL(10,2) DEFAULT 0,
    other_deductions DECIMAL(10,2) DEFAULT 0,
    total_deductions DECIMAL(10,2) GENERATED ALWAYS AS (pf_deduction + tax_deduction + other_deductions) STORED,
    gross_salary DECIMAL(10,2) GENERATED ALWAYS AS (basic_salary + hra + da + special_allowance) STORED,
    net_salary DECIMAL(10,2) GENERATED ALWAYS AS (gross_salary - total_deductions) STORED,
    payment_date DATE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processed', 'paid', 'failed')),
    payment_method VARCHAR(20) CHECK (payment_method IN ('bank_transfer', 'cash', 'cheque')),
    bank_account VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employee_id) REFERENCES employees_employee(id) ON DELETE CASCADE,
    UNIQUE(employee_id, month, year)
);

-- Indexes for performance
CREATE INDEX idx_payroll_employee_id ON payroll_payroll(employee_id);
CREATE INDEX idx_payroll_month_year ON payroll_payroll(month, year);
CREATE INDEX idx_payroll_status ON payroll_payroll(status);
```

### **7. Notification Table**
```sql
CREATE TABLE notifications_notification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    type VARCHAR(20) DEFAULT 'info' CHECK (type IN ('info', 'success', 'warning', 'error')),
    is_read BOOLEAN DEFAULT FALSE,
    action_url VARCHAR(200),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    read_at DATETIME,
    
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX idx_notification_user_id ON notifications_notification(user_id);
CREATE INDEX idx_notification_is_read ON notifications_notification(is_read);
CREATE INDEX idx_notification_created_at ON notifications_notification(created_at);
```

### **8. Audit Log Table**
```sql
CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    table_name VARCHAR(50) NOT NULL,
    record_id INTEGER NOT NULL,
    action VARCHAR(20) NOT NULL CHECK (action IN ('create', 'update', 'delete')),
    old_values TEXT,
    new_values TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE SET NULL
);

-- Indexes for performance
CREATE INDEX idx_audit_user_id ON audit_log(user_id);
CREATE INDEX idx_audit_table_name ON audit_log(table_name);
CREATE INDEX idx_audit_created_at ON audit_log(created_at);
```

## 🔗 Relationships & Constraints

### **Primary Keys**
- All tables use auto-incrementing integer primary keys
- Ensures uniqueness and efficient indexing

### **Foreign Keys**
- **Employee → User**: One-to-one relationship
- **Attendance → Employee**: Many-to-one relationship
- **Leave → Employee**: Many-to-one relationship
- **Payroll → Employee**: Many-to-one relationship
- **Notification → User**: Many-to-one relationship
- **Employee → Employee**: Self-referencing for manager relationship

### **Constraints**
- **UNIQUE**: Prevent duplicate usernames, emails, employee IDs
- **CHECK**: Validate enum values and data ranges
- **NOT NULL**: Ensure required fields are populated
- **FOREIGN KEY**: Maintain referential integrity

## 📈 Normalization & Performance

### **Normalization Levels**
- **First Normal Form (1NF)**: All atomic values, no repeating groups
- **Second Normal Form (2NF)**: All non-key attributes depend on entire primary key
- **Third Normal Form (3NF)**: No transitive dependencies

### **Denormalization for Performance**
- **Generated Columns**: Computed fields like total_hours, net_salary
- **Indexing Strategy**: Frequently queried fields are indexed
- **Composite Indexes**: Multi-column indexes for common query patterns

### **Performance Optimizations**
```sql
-- Composite index for attendance queries
CREATE INDEX idx_attendance_employee_date_status 
ON attendance_attendance(employee_id, date, status);

-- Index for payroll month/year queries
CREATE INDEX idx_payroll_employee_month_year 
ON payroll_payroll(employee_id, month, year);

-- Index for leave balance queries
CREATE INDEX idx_leavebalance_employee_type_year 
ON leaves_leavebalance(employee_id, leave_type, year);
```

## 🔍 Query Examples

### **Common HRMS Queries**

#### **1. Employee Attendance Summary**
```sql
SELECT 
    e.employee_id,
    u.first_name || ' ' || u.last_name as employee_name,
    COUNT(a.id) as total_days,
    SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) as present_days,
    SUM(CASE WHEN a.status = 'absent' THEN 1 ELSE 0 END) as absent_days,
    SUM(a.total_hours) as total_hours
FROM employees_employee e
JOIN auth_user u ON e.user_id = u.id
LEFT JOIN attendance_attendance a ON e.id = a.employee_id
WHERE a.date BETWEEN '2024-01-01' AND '2024-01-31'
GROUP BY e.id, e.employee_id, u.first_name, u.last_name;
```

#### **2. Leave Balance Calculation**
```sql
SELECT 
    e.employee_id,
    u.first_name || ' ' || u.last_name as employee_name,
    lb.leave_type,
    lb.total_days,
    lb.used_days,
    lb.remaining_days
FROM employees_employee e
JOIN auth_user u ON e.user_id = u.id
JOIN leaves_leavebalance lb ON e.id = lb.employee_id
WHERE lb.year = 2024
ORDER BY e.employee_id, lb.leave_type;
```

#### **3. Payroll Summary**
```sql
SELECT 
    e.department,
    COUNT(e.id) as employee_count,
    SUM(p.net_salary) as total_payroll,
    AVG(p.net_salary) as average_salary
FROM employees_employee e
JOIN payroll_payroll p ON e.id = p.employee_id
WHERE p.month = 1 AND p.year = 2024
GROUP BY e.department;
```

## 🛡️ Data Integrity & Security

### **Referential Integrity**
- Foreign key constraints prevent orphaned records
- ON DELETE CASCADE for related data cleanup
- ON DELETE SET NULL for optional relationships

### **Data Validation**
- CHECK constraints for enum values
- NOT NULL constraints for required fields
- UNIQUE constraints for business rules

### **Security Considerations**
- Password hashing with Django's built-in security
- Sensitive data encryption (salary information)
- Audit logging for all data modifications
- Role-based data access through application layer

## 📊 Database Statistics & Monitoring

### **Performance Metrics**
- Query execution time monitoring
- Index usage analysis
- Table size monitoring
- Connection pool management

### **Backup Strategy**
- Daily automated backups
- Point-in-time recovery capability
- Backup verification procedures
- Offsite backup storage

This database design provides a solid foundation for the Dayflow HRMS with proper normalization, performance optimization, and scalability considerations.
