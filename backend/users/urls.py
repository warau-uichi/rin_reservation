from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('auth/line-login/', views.line_login, name='line-login'),
    path('auth/me/', views.current_user, name='current-user'),
    path('auth/logout/', views.logout, name='logout'),
]