from django.urls import path
from . import views

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('place_order/', views.place_order, name='place_order'),
    path('payment/<str:order_number>/', views.demo_payment, name='demo_payment'),
    path('cancel/<str:order_number>/', views.cancel_order, name='cancel_order'),
    path('order_complete/<str:order_number>/', views.order_complete, name='order_complete'),
    path('track/<str:order_number>/', views.track_order, name='track_order'),
    path('track/<str:order_number>/status/', views.order_status, name='order_status'),
]
