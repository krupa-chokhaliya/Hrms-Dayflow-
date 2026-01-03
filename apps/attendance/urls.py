from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.AttendanceListCreateView.as_view(), name='attendance-list'),
    path('<int:pk>/', views.AttendanceDetailView.as_view(), name='attendance-detail'),
    path('check-in/', views.check_in, name='check-in'),
    path('check-out/', views.check_out, name='check-out'),
    path('my-attendance/', views.my_attendance, name='my-attendance'),
    path('summary/', views.attendance_summary, name='attendance-summary'),
    path('today/', views.today_attendance, name='today-attendance'),
    path('department/', views.department_attendance, name='department-attendance'),
]
