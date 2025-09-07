from django.urls import path
from . import views
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)

app_name = 'users'

urlpatterns = [
    # JWT Authentication
    path('auth/line-login/', views.line_login, name='line-login'),
    path('auth/me/', views.current_user, name='current-user'),
    path('auth/logout/', views.logout, name='logout'),
    
    # JWT Token Management
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token-verify'),
]