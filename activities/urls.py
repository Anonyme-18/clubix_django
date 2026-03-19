from django.urls import path
from . import views

app_name = 'activities'

urlpatterns = [
    path('', views.event_list, name='events'),
    path('<int:pk>/register/', views.register_event, name='register'),
]
