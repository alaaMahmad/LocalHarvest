from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('cart/', views.cart_view, name='cart_view'),
    path('add-to-cart/<int:produce_id>/', views.add_to_cart, name='add_to_cart'),
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('farmer-orders/', views.farmer_orders_view, name='farmer_orders'),
    path('order/<int:order_id>/update/', views.update_order_status, name='update_order_status'),
]