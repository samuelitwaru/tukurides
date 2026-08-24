from django.urls import path

from .views.auth import PassengerLoginView, PassengerSignupView, PassengerVerifyOTPView, RiderLoginView, RiderVerifyOTPView
from .views.orders import OrderCancelView, OrderCreateView, OrderDetailView
from .views.passengers import PaymentMethodCreateView, PaymentMethodListView, PaymentMethodSetDefaultView

app_name = 'rest'

urlpatterns = [
    # Auth
    path('auth/passenger/signup', PassengerSignupView.as_view(), name='passenger-signup'),
    path('auth/passenger/verify-otp', PassengerVerifyOTPView.as_view(), name='passenger-verify-otp'),
    path('auth/passenger/login', PassengerLoginView.as_view(), name='passenger-login'),
    path('auth/rider/login', RiderLoginView.as_view(), name='rider-login'),
    path('auth/rider/verify-otp', RiderVerifyOTPView.as_view(), name='rider-verify-otp'),

    # Orders
    path('orders', OrderCreateView.as_view(), name='order-create'),
    path('orders/<int:order_id>', OrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:order_id>/cancel', OrderCancelView.as_view(), name='order-cancel'),

    # Payment methods
    path('passengers/<int:passenger_id>/payment-methods', PaymentMethodListView.as_view(), name='payment-method-list'),
    path('passengers/<int:passenger_id>/payment-methods/create', PaymentMethodCreateView.as_view(), name='payment-method-create'),
    path('passengers/<int:passenger_id>/payment-methods/<int:method_id>/default', PaymentMethodSetDefaultView.as_view(), name='payment-method-default'),
]
