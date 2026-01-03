from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('', views.EmployeeListCreateView.as_view(), name='employee-list-create'),
    path('<int:pk>/', views.EmployeeDetailView.as_view(), name='employee-detail'),
    path('my-profile/', views.my_profile, name='my-profile'),
    path('update-my-profile/', views.update_my_profile, name='update-my-profile'),
    path('department-stats/', views.department_stats, name='department-stats'),
    path('search/', views.search_employees, name='search-employees'),
]
