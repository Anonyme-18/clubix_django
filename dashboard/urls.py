from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('club/profile/', views.update_club_profile, name='club_profile'),
    path('club/events/create/', views.create_event, name='create_event'),
    path('club/events/<int:pk>/edit/', views.edit_event, name='edit_event'),
    path('club/events/<int:pk>/delete/', views.delete_event, name='delete_event'),
]
