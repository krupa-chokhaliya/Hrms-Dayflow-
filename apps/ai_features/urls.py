from django.urls import path
from . import views

app_name = 'ai_features'

urlpatterns = [
    path('chatbot/', views.chatbot_response, name='chatbot-response'),
    path('suggestions/', views.chatbot_suggestions, name='chatbot-suggestions'),
]
