from django.urls import path
from . import views
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)

app_name = 'users'

urlpatterns = [
    # JWT Authentication
    path('line-login/', views.line_login, name='line-login'),
    path('staff-login/', views.staff_login, name='staff-login'),
    path('customers/search/', views.customer_search, name='customer-search'),
    path('customers/', views.customer_create, name='customer-create'),
    path('me/', views.current_user, name='current-user'),
    path('logout/', views.logout, name='logout'),
    
    # JWT Token Management
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token-verify'),
]
