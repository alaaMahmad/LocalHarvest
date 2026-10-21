from django.urls import path
from . import views

app_name = 'farms'

urlpatterns = [
    path('produces/', views.produce_list_view, name='produce_list'),
    path('produces/<int:produce_id>/', views.produce_detail_view, name='produce_detail'),
    path('farm/<int:farm_id>/', views.farm_detail_view, name='farm_detail'),
    path('cart/add/<int:produce_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_detail_view, name='cart_detail'),
]