from django.urls import path
from . import views

app_name = 'clubs'

urlpatterns = [
    path('', views.home, name='home'),
    path('clubs/', views.club_list, name='list'),
    path('clubs/create/', views.create_club, name='create'),
    path('clubs/<int:pk>/', views.club_detail, name='detail'),
    path('clubs/<int:pk>/join/', views.join_club, name='join'),
]
