# Dayflow HRMS - AI Features Design

## 🤖 AI Philosophy for Dayflow

### **Principles**
- **Rule-Based Logic**: No heavy ML models, use deterministic algorithms
- **Real Value Addition**: AI only where it genuinely improves user experience
- **Transparency**: Users should understand how AI decisions are made
- **Simplicity**: Easy to implement, debug, and maintain
- **Performance**: Fast response times with minimal computational overhead

### **Why Avoid Heavy ML?**
- **Beginner Friendly**: Easier for students to understand and implement
- **Maintainable**: Rule-based systems are easier to debug and modify
- **Resource Efficient**: No need for GPUs or complex infrastructure
- **Reliable**: Deterministic behavior, no model drift issues
- **Explainable**: Clear decision-making process

---

## 🤖 HR Chatbot

### **Purpose**
Provide instant HR-related assistance to employees, reducing administrative workload and improving employee experience.

### **Technology Stack**
- **Backend**: Python with rule-based pattern matching
- **Natural Language**: Simple keyword extraction and pattern matching
- **Data Source**: Real-time API calls to Django backend
- **Response Generation**: Template-based responses with dynamic data

### **Chatbot Architecture**

#### **Core Components**
```python
# apps/ai_features/chatbot.py

class HRChatbot:
    def __init__(self):
        self.intent_patterns = {
            'leave_balance': [
                'leave balance', 'how many leaves', 'remaining leaves',
                'leave days', 'available leaves'
            ],
            'leave_policy': [
                'leave policy', 'leave rules', 'how to apply leave',
                'leave procedure', 'leave approval'
            ],
            'salary_info': [
                'salary', 'pay', 'payslip', 'salary slip',
                'payment date', 'salary details'
            ],
            'attendance': [
                'attendance', 'check in', 'check out', 'working hours',
                'late policy', 'attendance policy'
            ],
            'holidays': [
                'holidays', 'leave days', 'company holidays',
                'public holidays', 'vacation days'
            ],
            'benefits': [
                'benefits', 'insurance', 'health benefits',
                'provident fund', 'gratuity'
            ]
        }
        
        self.response_templates = {
            'leave_balance': self._get_leave_balance_response,
            'leave_policy': self._get_leave_policy_response,
            'salary_info': self._get_salary_info_response,
            'attendance': self._get_attendance_response,
            'holidays': self._get_holidays_response,
            'benefits': self._get_benefits_response
        }
    
    def process_query(self, query, user_id):
        """Process user query and generate response"""
        # Preprocess query
        cleaned_query = self._preprocess_query(query)
        
        # Identify intent
        intent = self._identify_intent(cleaned_query)
        
        # Generate response
        if intent:
            response = self.response_templates[intent](user_id, cleaned_query)
        else:
            response = self._get_fallback_response()
        
        return response
    
    def _identify_intent(self, query):
        """Identify user intent using keyword matching"""
        query_words = set(query.lower().split())
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                pattern_words = set(pattern.lower().split())
                # Calculate similarity score
                if pattern_words.issubset(query_words) or \
                   any(word in query for word in pattern_words):
                    return intent
        
        return None
    
    def _get_leave_balance_response(self, user_id, query):
        """Get employee's leave balance"""
        try:
            # Fetch real-time data from database
            employee = Employee.objects.get(user_id=user_id)
            leave_balances = LeaveBalance.objects.filter(
                employee_id=employee.id, 
                year=datetime.now().year
            )
            
            response = "📊 **Your Leave Balance**\n\n"
            
            for balance in leave_balances:
                response += f"• {balance.leave_type.title()} Leave: {balance.remaining_days} days remaining\n"
            
            response += "\n💡 **Quick Actions:**\n"
            response += "• Type 'apply leave' to request leave\n"
            response += "• Type 'leave policy' to understand leave rules"
            
            return response
            
        except Exception as e:
            return "❌ Sorry, I couldn't fetch your leave balance. Please try again later."
    
    def _get_salary_info_response(self, user_id, query):
        """Get employee salary information"""
        try:
            employee = Employee.objects.get(user_id=user_id)
            current_month = datetime.now().month
            current_year = datetime.now().year
            
            payroll = Payroll.objects.filter(
                employee_id=employee.id,
                month=current_month,
                year=current_year
            ).first()
            
            if payroll:
                response = f"💰 **Your Salary Information**\n\n"
                response += f"• Basic Salary: ${payroll.basic_salary:,.2f}\n"
                response += f"• Allowances: ${payroll.total_allowances:,.2f}\n"
                response += f"• Deductions: ${payroll.total_deductions:,.2f}\n"
                response += f"• Net Salary: ${payroll.net_salary:,.2f}\n"
                response += f"• Status: {payroll.status.title()}\n"
                
                if payroll.payment_date:
                    response += f"• Payment Date: {payroll.payment_date}\n"
                
                response += "\n💡 **Quick Actions:**\n"
                response += "• Type 'download payslip' to get your payslip"
            else:
                response = "❌ Salary information for this month is not yet available."
            
            return response
            
        except Exception as e:
            return "❌ Sorry, I couldn't fetch your salary information. Please try again later."
```

### **Example Chatbot Interactions**

#### **Example 1: Leave Balance Query**
```
User: "How many leaves do I have left?"

Bot Response:
📊 **Your Leave Balance**

• Sick Leave: 8 days remaining
• Casual Leave: 5 days remaining
• Annual Leave: 12 days remaining

💡 **Quick Actions:**
• Type 'apply leave' to request leave
• Type 'leave policy' to understand leave rules
```

#### **Example 2: Leave Policy Query**
```
User: "What is the leave policy?"

Bot Response:
📋 **Leave Policy**

**Sick Leave:**
• 12 days per year
• Requires medical certificate for >2 days
• Cannot be carried forward

**Casual Leave:**
• 8 days per year
• Maximum 3 days at a time
• Requires prior approval

**Annual Leave:**
• 20 days per year
• Can be carried forward (max 10 days)
• Requires 2 weeks notice for >5 days

💡 **Quick Actions:**
• Type 'apply leave' to request leave
• Type 'leave balance' to check your balance
```

#### **Example 3: Salary Information**
```
User: "When will I get my salary?"

Bot Response:
💰 **Your Salary Information**

• Basic Salary: $4,500.00
• Allowances: $800.00
• Deductions: $650.00
• Net Salary: $4,650.00
• Status: Paid
• Payment Date: 2024-01-25

💡 **Quick Actions:**
• Type 'download payslip' to get your payslip
```

### **Chatbot Integration with Frontend**

#### **JavaScript Chat Handler**
```javascript
// frontend/static/js/chatbot.js

class ChatbotHandler {
    constructor() {
        this.chatContainer = document.getElementById('chatMessages');
        this.inputField = document.getElementById('chatInput');
        this.apiEndpoint = '/api/ai/chatbot/';
        
        this.initializeEventListeners();
        this.addWelcomeMessage();
    }
    
    initializeEventListeners() {
        const sendButton = document.querySelector('[onclick="sendMessage()"]');
        sendButton.addEventListener('click', () => this.sendMessage());
        
        this.inputField.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
    }
    
    sendMessage() {
        const message = this.inputField.value.trim();
        if (!message) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        this.inputField.value = '';
        
        // Show typing indicator
        this.showTypingIndicator();
        
        // Send to backend
        this.sendToBackend(message);
    }
    
    async sendToBackend(message) {
        try {
            const response = await axios.post(this.apiEndpoint, {
                query: message,
                context: 'hr_assistant'
            });
            
            this.hideTypingIndicator();
            this.addMessage(response.data.response, 'bot');
            
            // Add suggestions if available
            if (response.data.suggestions) {
                this.addSuggestions(response.data.suggestions);
            }
            
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage('Sorry, I encountered an error. Please try again.', 'bot');
        }
    }
    
    addMessage(message, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${sender} fade-in`;
        messageDiv.innerHTML = this.formatMessage(message);
        
        this.chatContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatMessage(message) {
        // Convert markdown-style formatting to HTML
        return message
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/• (.*?)(\n|$)/g, '<li>$1</li>')
            .replace(/<li>/g, '<ul style="margin: 0; padding-left: 20px;"><li>')
            .replace(/<\/li>/g, '</li></ul>')
            .replace(/<\/li><ul>/g, '</li>');
    }
    
    addSuggestions(suggestions) {
        const suggestionsDiv = document.createElement('div');
        suggestionsDiv.className = 'suggestions mt-2';
        
        suggestions.forEach(suggestion => {
            const button = document.createElement('button');
            button.className = 'btn btn-sm btn-outline-primary me-2 mb-2';
            button.textContent = suggestion;
            button.onclick = () => {
                this.inputField.value = suggestion;
                this.sendMessage();
            };
            suggestionsDiv.appendChild(button);
        });
        
        this.chatContainer.appendChild(suggestionsDiv);
        this.scrollToBottom();
    }
    
    showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.className = 'chat-message bot typing-indicator';
        indicator.innerHTML = '<i class="bi bi-three-dots"></i> Typing...';
        indicator.id = 'typingIndicator';
        this.chatContainer.appendChild(indicator);
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.remove();
        }
    }
}

// Initialize chatbot when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.chatbotHandler = new ChatbotHandler();
});
```

---

## 📊 Leave Prediction System

### **Purpose**
Help employees understand the likelihood of their leave requests being approved based on historical data and current context.

### **Technology**
- **Rule-Based Algorithm**: Deterministic logic based on HR policies
- **Historical Analysis**: Simple statistical analysis of past leave data
- **Context Awareness**: Current team workload, time of year, etc.
- **No ML**: Transparent and explainable predictions

### **Prediction Algorithm**

#### **Core Logic**
```python
# apps/ai_features/leave_predictor.py

class LeavePredictor:
    def __init__(self):
        self.factors = {
            'team_workload': 0.3,
            'past_attendance': 0.25,
            'leave_balance': 0.2,
            'time_of_year': 0.15,
            'department_policy': 0.1
        }
    
    def predict_approval_probability(self, employee_id, leave_type, start_date, end_date):
        """Predict the probability of leave approval"""
        
        # Calculate individual factor scores
        team_workload_score = self._calculate_team_workload_score(employee_id, start_date, end_date)
        past_attendance_score = self._calculate_past_attendance_score(employee_id)
        leave_balance_score = self._calculate_leave_balance_score(employee_id, leave_type)
        time_of_year_score = self._calculate_time_of_year_score(start_date)
        department_policy_score = self._calculate_department_policy_score(employee_id, leave_type)
        
        # Calculate weighted probability
        probability = (
            team_workload_score * self.factors['team_workload'] +
            past_attendance_score * self.factors['past_attendance'] +
            leave_balance_score * self.factors['leave_balance'] +
            time_of_year_score * self.factors['time_of_year'] +
            department_policy_score * self.factors['department_policy']
        )
        
        # Generate recommendation
        recommendation = self._generate_recommendation(probability, {
            'team_workload': team_workload_score,
            'past_attendance': past_attendance_score,
            'leave_balance': leave_balance_score,
            'time_of_year': time_of_year_score,
            'department_policy': department_policy_score
        })
        
        return {
            'probability': round(probability * 100, 1),
            'factors': {
                'team_workload': self._interpret_score(team_workload_score),
                'past_attendance': self._interpret_score(past_attendance_score),
                'leave_balance': self._interpret_score(leave_balance_score),
                'time_of_year': self._interpret_score(time_of_year_score),
                'department_policy': self._interpret_score(department_policy_score)
            },
            'recommendation': recommendation
        }
    
    def _calculate_team_workload_score(self, employee_id, start_date, end_date):
        """Calculate score based on team workload during leave period"""
        try:
            employee = Employee.objects.get(id=employee_id)
            department = employee.department
            
            # Count other employees on leave during the same period
            overlapping_leaves = Leave.objects.filter(
                employee__department=department,
                start_date__lte=end_date,
                end_date__gte=start_date,
                status='approved'
            ).exclude(employee_id=employee_id)
            
            # Calculate team size
            team_size = Employee.objects.filter(
                department=department,
                is_active=True
            ).count()
            
            # Calculate percentage of team on leave
            leave_percentage = len(overlapping_leaves) / team_size if team_size > 0 else 0
            
            # Score: Higher when fewer team members are on leave
            if leave_percentage < 0.1:
                return 1.0  # Excellent
            elif leave_percentage < 0.2:
                return 0.8  # Good
            elif leave_percentage < 0.3:
                return 0.6  # Fair
            else:
                return 0.3  # Poor
                
        except Exception:
            return 0.5  # Default to neutral
    
    def _calculate_past_attendance_score(self, employee_id):
        """Calculate score based on employee's past attendance"""
        try:
            # Get last 3 months attendance
            three_months_ago = datetime.now() - timedelta(days=90)
            attendance_records = Attendance.objects.filter(
                employee_id=employee_id,
                date__gte=three_months_ago
            )
            
            total_days = attendance_records.count()
            present_days = attendance_records.filter(status='present').count()
            
            if total_days == 0:
                return 0.5
            
            attendance_rate = present_days / total_days
            
            # Score based on attendance rate
            if attendance_rate >= 0.95:
                return 1.0  # Excellent
            elif attendance_rate >= 0.90:
                return 0.8  # Good
            elif attendance_rate >= 0.80:
                return 0.6  # Fair
            else:
                return 0.3  # Poor
                
        except Exception:
            return 0.5  # Default to neutral
    
    def _calculate_leave_balance_score(self, employee_id, leave_type):
        """Calculate score based on leave balance"""
        try:
            current_year = datetime.now().year
            leave_balance = LeaveBalance.objects.get(
                employee_id=employee_id,
                leave_type=leave_type,
                year=current_year
            )
            
            # Calculate percentage of leave used
            usage_percentage = leave_balance.used_days / leave_balance.total_days if leave_balance.total_days > 0 else 1
            
            # Score: Higher when more leave is available
            if usage_percentage < 0.5:
                return 1.0  # Excellent
            elif usage_percentage < 0.7:
                return 0.8  # Good
            elif usage_percentage < 0.9:
                return 0.6  # Fair
            else:
                return 0.3  # Poor
                
        except Exception:
            return 0.5  # Default to neutral
    
    def _calculate_time_of_year_score(self, start_date):
        """Calculate score based on time of year"""
        month = start_date.month
        
        # Define peak periods (lower scores)
        peak_periods = {
            12: 0.3,  # December (holidays)
            1: 0.4,   # January (new year)
            6: 0.5,   # June (summer)
            7: 0.5,   # July (summer)
        }
        
        return peak_periods.get(month, 0.8)  # Default to good for other months
    
    def _calculate_department_policy_score(self, employee_id, leave_type):
        """Calculate score based on department-specific policies"""
        try:
            employee = Employee.objects.get(id=employee_id)
            department = employee.department
            
            # Department-specific leave policies
            department_policies = {
                'IT': {
                    'sick': 0.9,  # IT generally lenient with sick leave
                    'casual': 0.7,
                    'annual': 0.8
                },
                'HR': {
                    'sick': 0.8,
                    'casual': 0.8,
                    'annual': 0.9
                },
                'Finance': {
                    'sick': 0.7,  # Finance more strict during month-end
                    'casual': 0.6,
                    'annual': 0.7
                }
            }
            
            return department_policies.get(department, {}).get(leave_type, 0.7)
            
        except Exception:
            return 0.7  # Default to neutral
    
    def _interpret_score(self, score):
        """Convert numeric score to descriptive text"""
        if score >= 0.8:
            return "Excellent"
        elif score >= 0.6:
            return "Good"
        elif score >= 0.4:
            return "Fair"
        else:
            return "Poor"
    
    def _generate_recommendation(self, probability, factors):
        """Generate human-readable recommendation"""
        if probability >= 80:
            return "High chance of approval. Your leave request looks good!"
        elif probability >= 60:
            return "Good chance of approval. Consider the factors above."
        elif probability >= 40:
            return "Moderate chance. You might want to consider alternative dates."
        else:
            return "Low chance of approval. Consider waiting for a better time or providing strong justification."
```

### **Leave Prediction API Integration**

#### **API Endpoint**
```python
# apps/ai_features/views.py

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .leave_predictor import LeavePredictor

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def leave_prediction(request):
    """Get leave approval prediction"""
    leave_type = request.GET.get('leave_type')
    days = int(request.GET.get('days', 1))
    
    # Calculate dates (assuming starting from tomorrow)
    start_date = datetime.now().date() + timedelta(days=1)
    end_date = start_date + timedelta(days=days-1)
    
    predictor = LeavePredictor()
    prediction = predictor.predict_approval_probability(
        employee_id=request.user.employee.id,
        leave_type=leave_type,
        start_date=start_date,
        end_date=end_date
    )
    
    return Response({
        'success': True,
        'prediction': prediction
    })
```

### **Frontend Integration**

#### **Leave Prediction UI**
```javascript
// frontend/static/js/leave_prediction.js

class LeavePrediction {
    constructor() {
        this.apiEndpoint = '/api/ai/leave-prediction/';
        this.initializeEventListeners();
    }
    
    initializeEventListeners() {
        const leaveTypeSelect = document.getElementById('leaveType');
        const startDateInput = document.getElementById('startDate');
        const endDateInput = document.getElementById('endDate');
        
        [leaveTypeSelect, startDateInput, endDateInput].forEach(element => {
            element.addEventListener('change', () => this.updatePrediction());
        });
    }
    
    async updatePrediction() {
        const leaveType = document.getElementById('leaveType').value;
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;
        
        if (!leaveType || !startDate || !endDate) {
            this.hidePrediction();
            return;
        }
        
        const days = this.calculateDays(startDate, endDate);
        
        try {
            const response = await axios.get(this.apiEndpoint, {
                params: { leave_type: leaveType, days: days }
            });
            
            this.displayPrediction(response.data.prediction);
            
        } catch (error) {
            console.error('Error fetching prediction:', error);
        }
    }
    
    calculateDays(startDate, endDate) {
        const start = new Date(startDate);
        const end = new Date(endDate);
        const diffTime = Math.abs(end - start);
        return Math.ceil(diffTime / (1000 * 60 * 60 * 24)) + 1;
    }
    
    displayPrediction(prediction) {
        const predictionDiv = document.getElementById('leavePrediction');
        if (!predictionDiv) return;
        
        const probabilityClass = this.getProbabilityClass(prediction.probability);
        
        predictionDiv.innerHTML = `
            <div class="alert alert-info">
                <h6><i class="bi bi-graph-up"></i> Leave Approval Prediction</h6>
                <div class="mb-2">
                    <strong>Probability: ${prediction.probability}%</strong>
                    <div class="progress mt-1">
                        <div class="progress-bar ${probabilityClass}" 
                             style="width: ${prediction.probability}%"></div>
                    </div>
                </div>
                
                <div class="row mt-3">
                    <div class="col-md-6">
                        <strong>Factors:</strong>
                        <ul class="small mb-0">
                            <li>Team Workload: ${prediction.factors.team_workload}</li>
                            <li>Past Attendance: ${prediction.factors.past_attendance}</li>
                            <li>Leave Balance: ${prediction.factors.leave_balance}</li>
                            <li>Time of Year: ${prediction.factors.time_of_year}</li>
                            <li>Department Policy: ${prediction.factors.department_policy}</li>
                        </ul>
                    </div>
                    <div class="col-md-6">
                        <strong>Recommendation:</strong>
                        <p class="small mb-0">${prediction.recommendation}</p>
                    </div>
                </div>
            </div>
        `;
        
        predictionDiv.style.display = 'block';
    }
    
    getProbabilityClass(probability) {
        if (probability >= 80) return 'bg-success';
        if (probability >= 60) return 'bg-info';
        if (probability >= 40) return 'bg-warning';
        return 'bg-danger';
    }
    
    hidePrediction() {
        const predictionDiv = document.getElementById('leavePrediction');
        if (predictionDiv) {
            predictionDiv.style.display = 'none';
        }
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    new LeavePrediction();
});
```

### **Example Prediction Output**

#### **High Probability Scenario**
```
📊 Leave Approval Prediction

Probability: 85%
[████████████████████████████████████████] 85%

Factors:
• Team Workload: Excellent
• Past Attendance: Excellent
• Leave Balance: Good
• Time of Year: Good
• Department Policy: Good

Recommendation: High chance of approval. Your leave request looks good!
```

#### **Low Probability Scenario**
```
📊 Leave Approval Prediction

Probability: 35%
[███████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 35%

Factors:
• Team Workload: Poor (3 team members already on leave)
• Past Attendance: Fair (85% attendance rate)
• Leave Balance: Fair (only 2 days remaining)
• Time of Year: Poor (December - peak holiday period)
• Department Policy: Fair

Recommendation: Low chance of approval. Consider waiting for a better time or providing strong justification.
```

## 🎯 Benefits of This AI Approach

### **For Students/Beginners**
- **Easy to Understand**: Rule-based logic is transparent
- **Debuggable**: Easy to trace decision-making process
- **Maintainable**: Simple to modify rules and logic
- **No Complex Dependencies**: No need for ML libraries or GPUs

### **For the Business**
- **Reliable**: Consistent behavior without model drift
- **Fast**: Quick response times
- **Explainable**: Clear reasoning for decisions
- **Cost Effective**: No expensive infrastructure needed

### **For Users**
- **Helpful**: Provides genuine assistance
- **Transparent**: Users understand how decisions are made
- **Responsive**: Quick answers to HR questions
- **Actionable**: Provides concrete next steps

This AI feature design provides real value while maintaining simplicity and reliability, perfect for a student-built HRMS system.
