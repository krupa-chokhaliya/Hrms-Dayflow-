from django.urls import path
from . import views

app_name = 'payroll'

urlpatterns = [
    path('', views.PayrollListCreateView.as_view(), name='payroll-list'),
    path('<int:pk>/', views.PayrollDetailView.as_view(), name='payroll-detail'),
    path('my-payroll/', views.my_payroll, name='my-payroll'),
    path('current-month/', views.current_month_payroll, name='current-month-payroll'),
    path('generate/', views.generate_payroll, name='generate-payroll'),
    path('summary/', views.payroll_summary, name='payroll-summary'),
    path('salary-slips/', views.salary_slips, name='salary-slips'),
    path('payslip/<int:payroll_id>/', views.download_payslip, name='download-payslip'),
    path('<int:payroll_id>/status/', views.update_payroll_status, name='update-payroll-status'),
    path('audit/', views.payroll_audit, name='payroll-audit'),
]
