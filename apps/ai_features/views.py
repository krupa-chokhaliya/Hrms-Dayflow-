from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from datetime import datetime, timedelta
import logging
import re

logger = logging.getLogger('dayflow')

class HRChatbot:
    def __init__(self):
        self.intent_patterns = {
            'leave_balance': [
                'leave balance', 'how many leaves', 'remaining leaves',
                'leave days', 'available leaves', 'my leave balance'
            ],
            'leave_policy': [
                'leave policy', 'leave rules', 'how to apply leave',
                'leave procedure', 'leave approval', 'leave types'
            ],
            'salary_info': [
                'salary', 'pay', 'payslip', 'salary slip',
                'payment date', 'salary details', 'net salary'
            ],
            'attendance': [
                'attendance', 'check in', 'check out', 'working hours',
                'late policy', 'attendance policy', 'my attendance'
            ],
            'holidays': [
                'holidays', 'leave days', 'company holidays',
                'public holidays', 'vacation days', 'holiday list'
            ],
            'benefits': [
                'benefits', 'insurance', 'health benefits',
                'provident fund', 'gratuity', 'employee benefits'
            ],
            'profile': [
                'profile', 'personal information', 'my details',
                'update profile', 'contact information'
            ]
        }
        
        self.response_templates = {
            'leave_balance': self._get_leave_balance_response,
            'leave_policy': self._get_leave_policy_response,
            'salary_info': self._get_salary_info_response,
            'attendance': self._get_attendance_response,
            'holidays': self._get_holidays_response,
            'benefits': self._get_benefits_response,
            'profile': self._get_profile_response
        }
    
    def process_query(self, query, user_id):
        """Process user query and generate response"""
        try:
            # Preprocess query
            cleaned_query = self._preprocess_query(query)
            
            # Identify intent
            intent = self._identify_intent(cleaned_query)
            
            # Generate response
            if intent:
                response = self.response_templates[intent](user_id, cleaned_query)
            else:
                response = self._get_fallback_response()
            
            return {
                'success': True,
                'response': response,
                'suggestions': self._get_suggestions(intent),
                'intent': intent
            }
            
        except Exception as e:
            logger.error(f"Chatbot error: {str(e)}")
            return {
                'success': False,
                'response': 'I apologize, but I encountered an error. Please try again.',
                'suggestions': []
            }
    
    def _preprocess_query(self, query):
        """Clean and normalize query"""
        # Convert to lowercase and remove extra spaces
        cleaned = ' '.join(query.lower().split())
        return cleaned
    
    def _identify_intent(self, query):
        """Identify user intent using keyword matching"""
        query_words = set(query.split())
        
        best_intent = None
        best_score = 0
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                pattern_words = set(pattern.split())
                # Calculate similarity score
                common_words = query_words & pattern_words
                if common_words:
                    score += len(common_words) / len(pattern_words)
            
            if score > best_score and score > 0.3:  # Minimum threshold
                best_score = score
                best_intent = intent
        
        return best_intent
    
    def _get_leave_balance_response(self, user_id, query):
        """Get employee's leave balance"""
        try:
            from apps.leaves.models import LeaveBalance
            from apps.employees.models import Employee
            
            employee = Employee.objects.get(user_id=user_id)
            current_year = timezone.now().date().year
            
            balances = LeaveBalance.objects.filter(
                employee_id=employee.id, 
                year=current_year
            ).select_related('leave_type')
            
            if balances:
                response = "📊 **Your Leave Balance**\n\n"
                for balance in balances:
                    response += f"• {balance.leave_type.name}: {balance.remaining_days} days remaining\n"
                
                response += "\n💡 **Quick Actions:**\n"
                response += "• Type 'apply leave' to request leave\n"
                response += "• Type 'leave policy' to understand leave rules"
            else:
                response = "📊 **Your Leave Balance**\n\n"
                response += "No leave balance information available. Please contact HR."
            
            return response
            
        except Exception as e:
            return "❌ Sorry, I couldn't fetch your leave balance. Please try again later."
    
    def _get_salary_info_response(self, user_id, query):
        """Get employee salary information"""
        try:
            from apps.employees.models import Employee
            from apps.payroll.models import Payroll
            
            employee = Employee.objects.get(user_id=user_id)
            current_month = timezone.now().date().month
            current_year = timezone.now().date().year
            
            payroll = Payroll.objects.filter(
                employee_id=employee.id,
                month=current_month,
                year=current_year
            ).first()
            
            if payroll:
                response = f"💰 **Your Salary Information**\n\n"
                response += f"• Basic Salary: ${payroll.basic_salary:,.2f}\n"
                response += f"• Allowances: ${payroll.hra + payroll.da + payroll.special_allowance:,.2f}\n"
                response += f"• Deductions: ${payroll.total_deductions:,.2f}\n"
                response += f"• Net Salary: ${payroll.net_salary:,.2f}\n"
                
                if payroll.payment_date:
                    response += f"• Payment Date: {payroll.payment_date}\n"
                
                response += f"• Status: {payroll.get_status_display()}\n"
                
                response += "\n💡 **Quick Actions:**\n"
                response += "• Type 'download payslip' to get your payslip"
            else:
                response = "💰 **Your Salary Information**\n\n"
                response += "Salary information for this month is not yet available."
                response += " Please check back later or contact HR."
            
            return response
            
        except Exception as e:
            return "❌ Sorry, I couldn't fetch your salary information. Please try again later."
    
    def _get_attendance_response(self, user_id, query):
        """Get attendance information"""
        try:
            from apps.employees.models import Employee
            from apps.attendance.models import Attendance
            
            employee = Employee.objects.get(user_id=user_id)
            today = timezone.now().date()
            
            # Check today's attendance
            today_attendance = Attendance.objects.filter(
                employee_id=employee.id,
                date=today
            ).first()
            
            if today_attendance:
                response = f"⏰ **Today's Attendance**\n\n"
                if today_attendance.check_in:
                    response += f"• Check-in: {today_attendance.check_in}\n"
                if today_attendance.check_out:
                    response += f"• Check-out: {today_attendance.check_out}\n"
                    response += f"• Total Hours: {today_attendance.total_hours}\n"
                else:
                    response += "• Status: Currently checked in\n"
                
                response += f"• Status: {today_attendance.get_status_display()}\n"
            else:
                response = "⏰ **Today's Attendance**\n\n"
                response += "You haven't checked in today.\n"
                response += "• Type 'check in' to record your attendance"
            
            response += "\n💡 **Quick Actions:**\n"
            response += "• Type 'check in' to mark your attendance\n"
            response += "• Type 'attendance history' to view past records"
            
            return response
            
        except Exception as e:
            return "❌ Sorry, I couldn't fetch your attendance information. Please try again later."
    
    def _get_leave_policy_response(self, user_id, query):
        """Get leave policy information"""
        response = "📋 **Leave Policy**\n\n"
        
        response += "**Sick Leave:**\n"
        response += "• 12 days per year\n"
        response += "• Requires medical certificate for >2 days\n"
        response += "• Cannot be carried forward\n\n"
        
        response += "**Casual Leave:**\n"
        response += "• 8 days per year\n"
        response += "• Maximum 3 days at a time\n"
        response += "• Requires prior approval\n\n"
        
        response += "**Annual Leave:**\n"
        response += "• 20 days per year\n"
        response += "• Can be carried forward (max 10 days)\n"
        response += "• Requires 2 weeks notice for >5 days\n\n"
        
        response += "**General Rules:**\n"
        response += "• Minimum 3 days notice required\n"
        response += "• Maximum 7 consecutive days\n"
        response += "• All leaves require manager approval"
        
        response += "\n💡 **Quick Actions:**\n"
        response += "• Type 'leave balance' to check your balance\n"
        response += "• Type 'apply leave' to request leave"
        
        return response
    
    def _get_holidays_response(self, user_id, query):
        """Get holiday information"""
        response = "🎉 **Company Holidays**\n\n"
        
        # Sample holiday list (in real app, this would come from database)
        holidays = [
            ("2024-01-01", "New Year's Day"),
            ("2024-01-26", "Republic Day"),
            ("2024-08-15", "Independence Day"),
            ("2024-10-02", "Gandhi Jayanti"),
            ("2024-12-25", "Christmas"),
        ]
        
        for date, name in holidays:
            response += f"• {date}: {name}\n"
        
        response += "\n💡 **Quick Actions:**\n"
        response += "• Type 'leave balance' to check your available leaves"
        
        return response
    
    def _get_benefits_response(self, user_id, query):
        """Get benefits information"""
        response = "🏥 **Employee Benefits**\n\n"
        
        response += "**Health Insurance:**\n"
        response += "• Comprehensive health coverage for you and your family\n"
        response += "• Cashless hospitalization facilities\n"
        response += "• Annual health check-up\n\n"
        
        response += "**Provident Fund:**\n"
        response += "• 12% of basic salary contributed\n"
        response += "• Employer contributes matching amount\n"
        response += "• Tax benefits under Section 80C\n\n"
        
        response += "**Other Benefits:**\n"
        response += "• Gratuity after 5 years of service\n"
        response += "• Performance-based bonuses\n"
        response += "• Training and development programs"
        
        return response
    
    def _get_profile_response(self, user_id, query):
        """Get profile information"""
        try:
            from apps.employees.models import Employee
            
            employee = Employee.objects.get(user_id=user_id)
            
            response = f"👤 **Your Profile**\n\n"
            response += f"• Employee ID: {employee.employee_id}\n"
            response += f"• Name: {employee.full_name}\n"
            response += f"• Department: {employee.department}\n"
            response += f"• Position: {employee.position}\n"
            response += f"• Email: {employee.email}\n"
            if employee.phone:
                response += f"• Phone: {employee.phone}\n"
            response += f"• Employment Type: {employee.get_employment_type_display()}\n"
            response += f"• Hire Date: {employee.hire_date}\n"
            
            response += "\n💡 **Quick Actions:**\n"
            response += "• Type 'update profile' to modify your information"
            
            return response
            
        except Exception as e:
            return "❌ Sorry, I couldn't fetch your profile information. Please try again later."
    
    def _get_fallback_response(self):
        """Default response for unrecognized queries"""
        responses = [
            "I'm here to help with HR-related queries. You can ask me about:\n"
            "• Leave balance and policies\n"
            "• Salary and payslips\n"
            "• Attendance information\n"
            "• Company holidays\n"
            "• Employee benefits\n"
            "• Profile information",
            
            "I can help you with leave requests, salary details, attendance records, and more. "
            "Try asking about 'leave balance', 'my salary', or 'today's attendance'.",
            
            "I'm your HR assistant! I can help with:\n"
            "📊 Leave management\n"
            "💰 Salary information\n"
            "⏰ Attendance tracking\n"
            "🎉 Holiday information\n"
            "🏥 Employee benefits"
        ]
        
        import random
        return random.choice(responses)
    
    def _get_suggestions(self, intent):
        """Get suggestions based on intent"""
        if intent == 'leave_balance':
            return ['apply leave', 'leave policy', 'leave history']
        elif intent == 'salary_info':
            return ['download payslip', 'tax information', 'salary history']
        elif intent == 'attendance':
            return ['check in', 'check out', 'attendance history']
        elif intent == 'leave_policy':
            return ['apply leave', 'leave balance', 'holiday list']
        else:
            return ['leave balance', 'my salary', 'today\'s attendance', 'company holidays']

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chatbot_response(request):
    """HR Chatbot endpoint"""
    try:
        query = request.data.get('query', '')
        context = request.data.get('context', 'hr_assistant')
        user_id = request.user.id
        
        if not query:
            return Response({
                'success': False,
                'message': 'Query is required'
            }, status=400)
        
        chatbot = HRChatbot()
        response = chatbot.process_query(query, user_id)
        
        return Response(response, status=200)
        
    except Exception as e:
        logger.error(f"Chatbot error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Chatbot service temporarily unavailable'
        }, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def chatbot_suggestions(request):
    """Get chatbot quick suggestions"""
    try:
        suggestions = [
            {'text': 'leave balance', 'description': 'Check your available leave days'},
            {'text': 'my salary', 'description': 'View your salary information'},
            {'text': 'today\'s attendance', 'description': 'Check today\'s attendance status'},
            {'text': 'apply leave', 'description': 'Request time off'},
            {'text': 'company holidays', 'description': 'View upcoming holidays'},
            {'text': 'employee benefits', 'description': 'Learn about your benefits'},
            {'text': 'leave policy', 'description': 'Understand leave rules'},
            {'text': 'download payslip', 'description': 'Get your payslip'}
        ]
        
        return Response({
            'success': True,
            'suggestions': suggestions
        }, status=200)
        
    except Exception as e:
        logger.error(f"Chatbot suggestions error: {str(e)}")
        return Response({
            'success': False,
            'message': 'Failed to load suggestions'
        }, status=500)
