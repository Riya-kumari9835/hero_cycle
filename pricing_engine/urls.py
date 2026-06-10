from django.urls import path
from .views import dashboard_view, PricingCalculateView

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('api/calculate-price/', PricingCalculateView.as_view(), name='api-calculate-price'),
]
