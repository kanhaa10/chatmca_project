from django.urls import path
from . import views

urlpatterns = [
    # The main chat page
    path('', views.chat_view, name='chat'),
    # The API endpoint to get a bot response
    path('get-response/', views.get_response, name='get_response'),
]
