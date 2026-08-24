from django.urls import path

from . import views

app_name = 'portal'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.portal_login, name='login'),
    path('logout/', views.portal_logout, name='logout'),

    path('riders/', views.rider_list, name='rider_list'),
    path('riders/create/', views.rider_create, name='rider_create'),
    path('riders/<int:pk>/', views.rider_update, name='rider_update'),
    path('riders/<int:pk>/delete/', views.rider_delete, name='rider_delete'),

    path('tukus/', views.tuku_list, name='tuku_list'),
    path('tukus/create/', views.tuku_create, name='tuku_create'),
    path('tukus/<int:pk>/', views.tuku_update, name='tuku_update'),
    path('tukus/<int:pk>/delete/', views.tuku_delete, name='tuku_delete'),

    path('payment-methods/', views.payment_method_list, name='payment_method_list'),
    path('payment-methods/create/', views.payment_method_create, name='payment_method_create'),
    path('payment-methods/<int:pk>/', views.payment_method_update, name='payment_method_update'),
    path('payment-methods/<int:pk>/delete/', views.payment_method_delete, name='payment_method_delete'),

    path('passengers/', views.passenger_list, name='passenger_list'),
    path('passengers/create/', views.passenger_create, name='passenger_create'),
    path('passengers/<int:pk>/', views.passenger_update, name='passenger_update'),
    path('passengers/<int:pk>/delete/', views.passenger_delete, name='passenger_delete'),
]
