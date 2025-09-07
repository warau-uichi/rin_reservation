from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    path('', views.ServiceListCreateView.as_view(), name='service-list-create'),
    path('<uuid:pk>/', views.ServiceDetailView.as_view(), name='service-detail'),
    path('available-staff/', views.get_available_staff_for_service, name='available-staff'),
]