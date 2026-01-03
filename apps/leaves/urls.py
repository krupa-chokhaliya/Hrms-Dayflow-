from django.urls import path
from . import views

app_name = 'leaves'

urlpatterns = [
    path('', views.LeaveListCreateView.as_view(), name='leave-list'),
    path('<int:pk>/', views.LeaveDetailView.as_view(), name='leave-detail'),
    path('my-leaves/', views.my_leaves, name='my-leaves'),
    path('balance/', views.leave_balance, name='leave-balance'),
    path('request/', views.request_leave, name='request-leave'),
    path('<int:leave_id>/approve/', views.approve_reject_leave, name='approve-reject-leave'),
    path('pending/', views.pending_leaves, name='pending-leaves'),
    path('summary/', views.leave_summary, name='leave-summary'),
    path('types/', views.leave_types, name='leave-types'),
    path('<int:leave_id>/cancel/', views.cancel_leave, name='cancel-leave'),
]
