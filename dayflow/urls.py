"""
URL configuration for dayflow project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/employees/', include('apps.employees.urls')),
    path('api/attendance/', include('apps.attendance.urls')),
    path('api/leaves/', include('apps.leaves.urls')),
    path('api/payroll/', include('apps.payroll.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/ai/', include('apps.ai_features.urls')),
    
    # Frontend routes
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login/', TemplateView.as_view(template_name='auth/login.html'), name='login'),
    path('signup/', TemplateView.as_view(template_name='signup.html'), name='signup'),
    path('logout/', TemplateView.as_view(template_name='logout.html'), name='logout'),
    path('dashboard/', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('profile/', TemplateView.as_view(template_name='profile.html'), name='profile-page'),
    path('employees/', TemplateView.as_view(template_name='employees.html'), name='employees-page'),
    path('attendance/', TemplateView.as_view(template_name='attendance.html'), name='attendance-page'),
    path('leaves/', TemplateView.as_view(template_name='leaves.html'), name='leaves-page'),
    path('payroll/', TemplateView.as_view(template_name='payroll.html'), name='payroll-page'),
    path('chatbot/', TemplateView.as_view(template_name='ai/chatbot.html'), name='chatbot-page'),
    path('test-api/', TemplateView.as_view(template_name='test_api.html'), name='test-api'),
    path('test/', TemplateView.as_view(template_name='test_api.html'), name='test-api'),
    path('api-test/', TemplateView.as_view(template_name='api_test.html'), name='api-test'),
    path('auth-test/', TemplateView.as_view(template_name='auth_test.html'), name='auth-test'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
